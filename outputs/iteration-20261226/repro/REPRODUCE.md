# Reproducing the OCS study

Use the **source-only distribution** to test the program. Use the **controlled archives** on the authorised computer to check the actual research. A working copy of today's application is distinct from both frozen versions. The retained experiments require no new API calls. Opening the public package does not load railway material.

## 1. Run the source-only example

[OCS_QA_source.zip](../../midterm-2027-01-04/OCS_QA_source.zip) contains an explicit allowlist of application code, dictionaries, tests, dependencies, tools and an empty-key configuration example. Extract into a fresh directory on Windows. Use Python 3.12 and run PowerShell there. The fallback below uses the author's Anaconda installation. If the launcher is missing, substitute the actual path to your own Python 3.12 interpreter.

```powershell
Set-Location project/qa_system
if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv-win
} else {
    & "$HOME\anaconda3\python.exe" -m venv .venv-win
}
$py = '.\.venv-win\Scripts\python.exe'
& $py -m pip install -r requirements-lock-windows.txt
& $py -m pip check
& $py -I -B -X utf8 tools/offline_example.py
& $py -I -B -X utf8 -m pytest -q
.\start_windows.cmd
```

The example creates two fictional booklet files and a temporary database. A retrieval request returns the blue edition and a second request returns the green one. A missing year stops. An intentionally reversed permission fails validation. Both file texts and identifiers are fictional. The example runs offline. The web app starts empty, so use the collection tab to import a permitted PDF or DOCX. BM25 is local. The archival playback and dedicated student workspace require private files that are deliberately absent. No credentials are needed for this walkthrough.

The [verification record](../checks/software.json) covers 249 tests on the project and a second run on a new extraction with the installed Windows dependencies, plus a clean pip dependency check. A [third run](../checks/clean-install.json) used a new virtual environment with system packages disabled. It checked the exact installed versions, a blank database, the command-line example and three tabs in Chrome before running the suite. All three runs used the same computer. Independent installation on another machine remains untested.

## 2. Restore the recorded experiments

Run the remaining commands from the original repository root. The project venv provides runtime packages. The separate document environment used here contains Word and PowerPoint automation, Chrome, Playwright, PyMuPDF, pypdf and media tools. Keep the original private research folders, selected document paths and permission records available locally. Do not put credentials in command lines.

```powershell
$py = '.\project\qa_system\.venv-win\Scripts\python.exe'
$docs = "$HOME\anaconda3\python.exe"
$dir = '.\outputs\iteration-20261226'
& $py -I -B -X utf8 "$dir\repro\verify_snapshots.py" all
& $py -I -B -X utf8 -m ocs_qa.student status
& $py -I -B -X utf8 "$dir\repro\verify_comparisons.py"
```

The [comparison check](../checks/comparison.json) tests two encodings of the same provisional data, including changes to synthetic copies in memory. It compares six pairs of numerators and denominators for each configuration. It neither assigns a student score nor estimates agreement.

To repeat the new-environment installation from the full repository, use the document interpreter with Playwright and an installed Chrome browser. The first line below downloads pinned wheels and prepares the jieba wheel locally. Skip that line when the verified cache is already present. On this machine the second line verified all 55 cached wheels, including the build dependency, before a local installation with the pip index disabled. The cache and the private runtime are excluded from the review package. The check verifies consistency with the local wheel manifest. It does not authenticate the initial download independently.

```powershell
& $docs -B -X utf8 "$dir\repro\wheel_cache.py"
& $docs -B -X utf8 "$dir\repro\clean_install.py" --wheels ".\project\qa_system\runtime\iteration-20261226\wheels"
```

The [restoration receipt](../checks/restoration.json) records both checksums and the zero-call policy. Each restoration runs the extracted program in a fresh temporary directory with a socket restriction and no provider credentials. The wrapper checks the path of the imported package.

- For November, [the original Windows archive](../../closing/repro/OCS_Public_Code_submission-v2.zip) and `project/qa_system/runtime/closing_delivery/closing-v1/OCS_Controlled_Research.zip` provide matching code and private data. The original restore routine relocates the database and checks the 25 indexed standard files, settings, software, vectors and frozen inputs. There were 15 original files. One compilation contained 11 separately numbered standards, exported with recorded offsets to the original pages. It recomputes the first-attempt summary, compares every field to the archived, local and repository copies and deletes the temporary extraction.
- For December, [the supplemental archive](OCS_Supplement_Code_6406929.zip) contains the code committed before the diagnostic and the locked design. The runner checks the database, actual local sources, reserved clause plan, 64 request receipts, vectors, 144 rankings, eight fixed-passage drafts and 16 paired decisions. It refuses a mismatch. The main application subsequently received improved gram and text checks, so the live source is expected to fail the original code-identity test. Use the archived revision. The script's package mode verifies the archive against local Git revision 6406929 without replacing it.
- The 400 November attempts include nine citation failures. Nine recovery attempts remain separate. The December paired-model replay, clause diagnostic and 26 December diagnostics have separate populations. Rerunning generation with today's endpoint would constitute another experiment.

## 3. Recheck current behaviour locally

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
& $py -B -X utf8 "$dir\control_checks.py"
& $py -B -X utf8 "$dir\screen_checks.py"
& $py -B -X utf8 "$dir\replay_population.py"
& $py -B -X utf8 "$dir\postcheck.py"
& $py -B -X utf8 "$dir\analyse.py"
& $docs -B -X utf8 "$dir\browser_check.py"
& $docs -B -X utf8 "$dir\portfolio\test_preflight.py"
```

The browser exercise copies the index to an ephemeral folder, blocks non-loopback connections and starts a private local service. It performs real BM25 searches, follows the PDF links, replays archived answers, changes the evidence example using the keyboard and tests two viewport widths. It checks that the original database has not changed. The replay needs permission to open the local documents. Temporary screenshots stay in the ignored runtime.

The 16 paired number examples and 12 question-intent checks come from development tests. A direct prohibition reversal is caught, whereas a paraphrase such as describing a prohibited flaw as acceptable can still escape the check. The [first display study](../checks/display.json) and [current comparison](../checks/display-core-v2.json) use identical counts on the historical material. The [later replay](../checks/display-final.json) also records the fixed-passage controls. None of these tests determines operational or engineering safety.

## 4. Regenerate documents only in a working copy

Use the legacy template files from the repository, installed Calibri and Microsoft Office. The figure and report builders consume the saved statistics. They write working documents and previews. Save any personal edits before rebuilding. PDF metadata may change when Office exports again.

```powershell
& $docs -B -X utf8 "$dir\figures.py"
& $py -B -X utf8 "$dir\paper.py"
& $docs -B -X utf8 "$dir\render_paper.py"
```

Student review works through [the separate local instructions](../本人原文复核.md). Do not mix the assistant judgements with an incomplete student pass. Preserve the original scores and cite the actual completion date, disagreement counts and remaining uncertainties in any later revision. No reviewer identity, access URL or signature belongs in the public package.
