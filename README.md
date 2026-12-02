[![GitHub - Project License](https://img.shields.io/github/license/gRodrigues03/python-lightningcss)](https://github.com/gRodrigues03/python-lightningcss)

# python-lightningcss

python-lightningcss offers PyO3 bindings to the lightningcss library. Presently
only a subset of functionality is exposed, intended for integration into a
Python-centric web application rather than a JavaScript-based workflow. If the
latter is needed, consider using the [official npm lightningcss module, parcel,
or webpack](https://lightningcss.dev/docs.html) instead.

## Installation

Add these settings to the `pyproject.toml` of the project that uses
`lightningcss`. Point the index at a tag available on
[GitHub Releases](https://github.com/gRodrigues03/python-lightningcss/releases),
and match the dependency version to that tag.

```toml
[project]
requires-python = ">=3.11"
dependencies = ["lightningcss==0.3.1"]

[tool.uv]
no-build-package = ["lightningcss"]

[tool.uv.sources]
lightningcss = { index = "lightningcss-releases" }

[[tool.uv.index]]
name = "lightningcss-releases"
url = "https://github.com/gRodrigues03/python-lightningcss/releases/expanded_assets/v0.3.1"
format = "flat"
explicit = true
```

Run `uv sync` on either Windows or Linux. `uv` picks the matching prebuilt wheel
for standard CPython 3.11 or later from the same release.

If the release requires GitHub sign-in, download its `.whl` assets into `wheels/`
in the consuming project and set the index URL to `"./wheels"`.

Pushing a tag such as `v0.3.1` starts the workflow. CI builds the Linux and
Windows wheels and attaches them to a GitHub release once the tests pass.

## Usage

```py
import lightningcss

parser_flags = lightningcss.calc_parser_flags(nesting=True)

input_css = """
.navbar {
    margin: 0;

    a {
        padding-left: 0;
        padding-right: 0;
        padding-top: 5px;
        padding-bottom: 5px;
    }
}
"""

output_css = lightningcss.process_stylesheet(
    input_css,
    filename="abc.css",
    browsers_list = ['defaults'],
)
```

The `filename` keyword parameter is only used for displaying error messages from
the parser. When using `browsers_list`, lightningcss will try to transpile the
code to be compatible with the specified
[browserslist target](https://browsersl.ist/).

All resources referenced via `@import` are resolved relative to the main file.
