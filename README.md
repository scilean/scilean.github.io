# scilean.github.io

The website of the SciLean projects, <https://scilean.github.io/>, and the only repository that publishes one.
The parts come from the repositories below. The workflow `.github/workflows/deploy.yml` puts them together
and publishes them on every push to `main` and every night.

| path | made by |
|---|---|
| `index.html`, `assets/` | written by hand in this repository |
| the code examples of the title page, `assets/hero/` | `scripts/examples.sh`, from `examples/Hero/`, SubVerso and Verso; `scripts/assemble.sh` puts each at its marker `<!-- example:NAME -->` in `index.html` |
| `reference/` | [SciLeanDocs](https://github.com/scilean/SciLeanDocs), doc-gen4 |
| `manual/` | [SciLeanManual](https://github.com/scilean/SciLeanManual), Verso |
| `blog/<number>/` | [SciLeanBlog](https://github.com/scilean/SciLeanBlog), one Lean project per post; `scripts/blog_posts.py` puts each into the header, footer and style of the site |
| `blog/index.html` | `scripts/blog_index.py`, from the posts in `blog/` |
| `benchmarks/index.html` | written by hand in this repository: the overview of the benchmarks |
| `benchmarks/ad/` | the AD viewer (GradBench), in this repository; `results.json` comes from the logs of a GradBench run by `scripts/ad_results.py` |
| `benchmarks/blas/` (not committed) | [NumLeanPerf](https://github.com/scilean/NumLeanPerf), `benchmarks/site` and `benchmarks/results` |
| `nativefalse/` (not committed) | [NumLeanNativeFalse](https://github.com/scilean/NumLeanNativeFalse), `scripts/site.py`; `scripts/frame_page.py`, see below |

The reference and the manual keep the layout of doc-gen4 and Verso, with the header, the fonts and the colours of the
site: `scripts/frame_docs.py` puts the header, with their search box in it, and the stylesheets into their pages.
`assets/theme.css` has the colours, the fonts and the header of every page of the site; `assets/docs.css`,
`assets/reference.css` and `assets/manual.css` fit the two generators to it. Check these after a bump of doc-gen4 or Verso.

`scripts/frame_page.py` puts the pages of the benchmarks and of the soundness results into the header, footer and
style of the site, and gives each page of the benchmarks the bar of its sections. A new section of the benchmarks is
an entry in `BENCHMARKS` of `scripts/site_shell.py`, one on `benchmarks/index.html` and a line in
`scripts/assemble.sh`.

Comments under the blog posts are the discussions of this repository, through
[giscus](https://giscus.app/).

## Browse locally

```sh
scripts/preview.sh
```

This copies the site into `_preview/`, adds everything built in the repositories next to this one
(drafts of blog posts included) and serves it at <http://localhost:8000/>. `_preview/` is never
committed.

## Update

A change of the benchmarks or the soundness results needs nothing here: merge it in its own repository, and
the nightly run publishes it. To publish at once, run the workflow `deploy` from the Actions page. GitHub
turns the nightly run off after 60 days without a commit here; the Actions page turns it on again.

The reference, the manual and the blog need a Lean build, so they are built by hand and committed here.
Build the parts you changed in their repositories, cloned next to this one. Then run
`scripts/update.sh`, commit and push. The script copies whatever is built and leaves the rest as it is. A
published blog post stays here even when its project is never built again, and the script refuses to
publish a draft. Both scripts end by listing the links of the title page and the blog index that lead
nowhere.

## Code examples

The examples on the title page are Lean files in `examples/Hero/`. The part of a file between
`-- ANCHOR: hero` and `-- ANCHOR_END: hero` is shown. After changing an example, or after a library
it uses has a new version, run

```sh
scripts/examples.sh            # all examples
scripts/examples.sh numlean    # only some
```

and commit. The script elaborates each example in the workspace of the reference, SciLeanDocs, which has all
the libraries at the release tag, renders it with Verso into `assets/hero/`. `index.html` has only a
marker `<!-- example:NAME -->` for each, which `scripts/assemble.sh` replaces by the code, so the page stays short to edit. Hovers, proof states and the output of `#eval` all come from Lean. An example with
an error stops the script. SciLeanDocs must be built, and the NumLeanOpenCL example needs an
OpenCL device. The first run builds SubVerso and Verso under `.tools/` and `scripts/hero-render/`,
which takes a few minutes.
