# Open with VS Code

Alfred workflow for opening files or folders in Visual Studio Code, with file
search scoped to the current Finder folder.

## Usage

Use the `code` keyword:

```text
code
code ~/Desktop
code /path/to/project
code config
code user api
```

Without a query, the workflow opens the current Finder selection. If nothing is
selected, it opens the current Finder window folder. With a typed path, it opens
that path in Visual Studio Code. With any other query, it searches files and
folders inside the current Finder window folder.

If exactly one folder is selected in Finder, search queries are scoped to that
selected folder instead of the current Finder window folder.

Search queries are split on spaces, and every term must appear in the relative
path. For example, `code user api` can match `src/user/api.py`.

The search skips common generated directories such as `.git`, `node_modules`,
`.venv`, `dist`, `build`, and `target`.

The workflow also provides an Alfred File Action named `Open with Visual Studio
Code` for opening selected files or folders.

## Requirements

- Alfred 5 with Powerpack
- Visual Studio Code at `/Applications/Visual Studio Code.app`
- Finder access permission for Alfred if macOS prompts for it

This workflow is adapted from
<https://github.com/alexchantastic/alfred-open-with-vscode-workflow>.
