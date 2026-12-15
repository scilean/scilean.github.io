import Verso.Code.Highlighted
import Verso.Code.Highlighted.WebAssets
import SubVerso.Module
import SubVerso.Highlighting.Anchors

/-!
Renders the website's hero examples to HTML.

Usage: `hero-render OUTDIR NAME=MODULE.json ...`

Each `MODULE.json` is the output of `subverso-extract-mod` for one example file. The part of the file
between `-- ANCHOR: hero` and `-- ANCHOR_END: hero` is rendered to `OUTDIR/NAME.html`, with the
output of each `#eval` shown on the line after it. The hover content of all examples is written to
`OUTDIR/docs.js`, and the scripts and styles that show it to `OUTDIR`.
-/

open Lean
open SubVerso.Highlighting
open SubVerso.Module
open Verso.Code
open Verso.Code.Hover (State)
open Verso.Output (Html)

/-- Removes the info messages from the spans of `hl`, returning them in order. -/
partial def takeInfos : Highlighted → Array (Highlighted.MessageContents Highlighted) × Highlighted
  | .span infos hl =>
    let (inner, hl) := takeInfos hl
    let mine := infos.filterMap fun (k, m) => if k == .info then some m else none
    let rest := infos.filter (·.1 != .info)
    (mine ++ inner, if rest.isEmpty then hl else .span rest hl)
  | .seq hls =>
    let rs := hls.map takeInfos
    (rs.flatMap (·.1), .seq (rs.map (·.2)))
  | .tactics info s e hl =>
    let (inner, hl) := takeInfos hl
    (inner, .tactics info s e hl)
  | hl => (#[], hl)

/-- Splits `hl` into the command and the whitespace and comments after its last token. -/
partial def splitTrailing : Highlighted → Highlighted × String
  | .text s => (.seq #[], s)
  | .seq hls =>
    match hls.back? with
    | none => (.seq #[], "")
    | some last =>
      let (last, trailing) := splitTrailing last
      (.seq (hls.pop.push last), trailing)
  | hl => (hl, "")

/-- Drops the whitespace at the end of a message. -/
partial def trimEnd : Highlighted.MessageContents Highlighted → Highlighted.MessageContents Highlighted
  | .text s => .text (String.ofList (s.toList.reverse.dropWhile Char.isWhitespace).reverse)
  | .append ms =>
    match ms.back? with
    | none => .append ms
    | some last => .append (ms.pop.push (trimEnd last))
  | m => m

/-- The code of `item`; for an `#eval`, its output follows on the next line. -/
def itemCode (item : ModuleItem) : Highlighted :=
  if item.kind != `Lean.Parser.Command.eval then item.code else
  let (outputs, code) := takeInfos item.code
  if outputs.isEmpty then item.code else
  let (cmd, trailing) := splitTrailing code
  let out := outputs.map fun m => Highlighted.seq #[.text "\n", .point .info (trimEnd m)]
  .seq (#[cmd] ++ out ++ #[.text trailing])

/-- Whether `hl` contains an error message. -/
partial def hasError : Highlighted → Bool
  | .span infos hl => infos.any (·.1 == .error) || hasError hl
  | .point k _ => k == .error
  | .seq hls => hls.any hasError
  | .tactics _ _ _ hl => hasError hl
  | _ => false

def context : HighlightHtmlM.Context Verso.Doc.Genre.none where
  linkTargets := {}
  traverseContext := ()
  definitionIds := {}
  options := {}

def renderOne (name : String) (file : System.FilePath) : StateT (State Html) IO String := do
  let json ← IO.ofExcept <| Json.parse (← IO.FS.readFile file)
  let mod ← IO.ofExcept (Module.fromJson? json)
  let hl := Highlighted.seq (mod.items.map itemCode)
  let anchored ← match hl.anchored with
    | .ok a => pure a
    | .error e => throw <| IO.userError s!"{file}: {e}"
  let some hero := anchored.anchors["hero"]?
    | throw <| .userError s!"{file}: no `-- ANCHOR: hero`"
  if hasError hero then
    throw <| .userError s!"{file}: the example has errors"
  let html ← fun st => pure ((hero.blockHtml s!"hero-{name}").run context |>.run st)
  return html.render

def main (args : List String) : IO UInt32 := do
  let outDir :: specs := args
    | IO.eprintln "Usage: hero-render OUTDIR NAME=MODULE.json ..."; return 1
  IO.FS.createDirAll outDir
  let mut st : State Html := {}
  for spec in specs do
    let [name, file] := spec.splitOn "="
      | IO.eprintln s!"Expected NAME=MODULE.json, got {spec}"; return 1
    let (html, st') ← (renderOne name file).run st
    st := st'
    IO.FS.writeFile (outDir / s!"{name}.html") html
  -- The hover content is a script rather than a JSON file that the page fetches, because browsers
  -- refuse `fetch` on a page opened from disk.
  IO.FS.writeFile (outDir / "docs.js") ("const heroDocs = " ++ st.dedup.docJson.compress ++ ";\n")
  IO.FS.writeFile (outDir / "highlighting.js") (highlightingJs "Promise.resolve(heroDocs)")
  IO.FS.writeFile (outDir / "highlighting.css") highlightingStyle
  IO.FS.writeFile (outDir / "popper.min.js") Highlighted.WebAssets.popper
  IO.FS.writeFile (outDir / "tippy.min.js") Highlighted.WebAssets.tippy
  IO.FS.writeFile (outDir / "tippy-border.css") Highlighted.WebAssets.tippy.border.css
  return 0
