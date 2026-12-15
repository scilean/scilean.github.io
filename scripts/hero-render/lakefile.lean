import Lake
open Lake DSL

-- Renders the hero examples, extracted by SubVerso, to HTML with Verso.
package «hero-render»

require verso from git "https://github.com/leanprover/verso.git" @ "v4.37.0-rc2"

lean_exe «hero-render» where
  root := `Main
