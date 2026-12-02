[![GitHub - Project License](https://img.shields.io/github/license/gRodrigues03/python-lightningcss)](https://github.com/gRodrigues03/python-lightningcss)

# python-lightningcss

python-lightningcss offers PyO3 bindings to the lightningcss library. Presently
only a subset of functionality is exposed, intended for integration into a
Python-centric web application rather than a JavaScript-based workflow. If the
latter is needed, consider using the [official npm lightningcss module, parcel,
or webpack](https://lightningcss.dev/docs.html) instead.

## Installation

Choose a prebuilt wheel for your platform from [GitHub Releases](https://github.com/gRodrigues03/python-lightningcss/releases).
The wheels support standard CPython 3.11 and later.

From the project that uses `lightningcss`, run `uv add --no-build` with the
wheel's download URL. For Windows x64, once the `v0.3.1` release is available:

```sh
uv add --no-build "https://github.com/gRodrigues03/python-lightningcss/releases/download/v0.3.1/lightningcss-0.3.1-cp311-abi3-win_amd64.whl"
```

If the download requires signing in to GitHub, save the wheel in your project
and pass its local path to `uv add --no-build`.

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
    parser_flags = parser_flags,
    browsers_list = ['defaults'],
    minify = True,
)
```

The `filename` keyword parameter is only used for displaying error messages from
the parser. When using `browsers_list`, lightningcss will try to transpile the
code to be compatible with the specified
[browserslist target](https://browsersl.ist/).

This package also supports creating a CSS bundle where all `@import` rules are
resolved into a single stylesheet:

```py
bundled_css = lightningcss.bundle_css(
    "main.css",
    browsers_list = ["defaults"],
    minify = False,
)
```

All resources referenced via `@import` are resolved relative to the main file.
