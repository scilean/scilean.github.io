"""Makes SubVerso's subverso-extract-mod load the native code listed in Lake's module setup.

`lean` loads the dynlibs and plugins of a module's setup before elaborating it, and #eval needs
them to run compiled code. The extractor imports through the setup but does not load them.
Usage: patch_subverso.py ExtractModule.lean (does nothing if the file is already patched).
"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
marker = "-- Load the native code the setup lists"
if marker in src:
    sys.exit(0)
old = """      let setupJson? ← setupFile?.mapM IO.FS.readFile
      let env ← Compat.importModules imports {} (isModule := isModule) (asServer := asServer) (setupJson? := setupJson?)
"""
new = """      let setupJson? ← setupFile?.mapM IO.FS.readFile
      -- Load the native code the setup lists, as `lean` does, so that `#eval` can run it.
      let env ← match setupJson? with
        | none => Compat.importModules imports {} (isModule := isModule) (asServer := asServer)
        | some json => do
          let setup : ModuleSetup ← IO.ofExcept (Json.parse json >>= fromJson?)
          setup.dynlibs.forM Lean.loadDynlib
          let level := if isModule then if asServer then .server else .exported else .private
          Lean.importModules imports {} (plugins := setup.plugins) (loadExts := true)
            (level := level) (arts := setup.importArts)
"""
if src.count(old) != 1:
    sys.exit(f"{path}: the code to patch was not found; SubVerso changed")
src = src.replace(old, new).replace(
    "import SubVerso.Module\n", "import SubVerso.Module\nimport Lean.LoadDynlib\nimport Lean.Setup\n", 1)
open(path, "w", encoding="utf-8").write(src)
