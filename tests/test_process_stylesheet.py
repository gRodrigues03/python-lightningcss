"""Tests for ``lightningcss.process_stylesheet``.

Signature under test (see lightningcss.pyi)::

    process_stylesheet(code, /, filename="", browsers_list=None) -> str

Output is always minified. There is no ``minify``/``error_recovery`` option and
no file-based API, so every test here works on in-memory strings.
"""

import pytest

import lightningcss as lcss


# --------------------------------------------------------------------------
# Minification
# --------------------------------------------------------------------------

def test_minify():
    code = ".content { margin-inline: 3vw; padding: 1rem 2rem 1rem 2rem; }"
    expected = ".content{margin-inline:3vw;padding:1rem 2rem}"

    assert lcss.process_stylesheet(code) == expected


def test_output_is_always_minified_multiline_input():
    code = "a {\n  color: red;\n}\n\n\nb {\n  color: blue;\n}\n"

    assert lcss.process_stylesheet(code) == "a{color:red}b{color:#00f}"


def test_empty_input():
    assert lcss.process_stylesheet("") == ""


def test_empty_rule_is_dropped():
    assert lcss.process_stylesheet("a{}") == ""


def test_comments_are_stripped():
    assert lcss.process_stylesheet("/* hi */ a { color: red }") == "a{color:red}"


def test_color_is_shortened():
    assert lcss.process_stylesheet("a { color: blue }") == "a{color:#00f}"


def test_rgba_becomes_hex_alpha():
    result = lcss.process_stylesheet("a{background:rgba(255,0,0,.5)}")
    assert result == "a{background:#ff000080}"


def test_shorthand_is_merged():
    result = lcss.process_stylesheet("a{margin:0 0 0 0;color:#ff0000}")
    assert result == "a{color:red;margin:0}"


def test_calc_is_folded():
    assert lcss.process_stylesheet("a{width:calc(1px + 2px)}") == "a{width:3px}"


def test_duplicate_rules_are_deduplicated():
    assert lcss.process_stylesheet("a{color:red} a{color:red}") == "a{color:red}"


def test_identical_declarations_are_merged_into_selector_list():
    result = lcss.process_stylesheet("a{color:red} b{color:red}")
    assert result == "a,b{color:red}"


def test_media_query_range_syntax():
    result = lcss.process_stylesheet("@media (min-width: 640px){a{color:red}}")
    assert result == "@media (width>=640px){a{color:red}}"


def test_font_face_is_preserved():
    code = "@font-face{font-family:x;src:url(a.woff2)}"
    assert lcss.process_stylesheet(code) == code


def test_non_ascii_content_is_preserved():
    assert lcss.process_stylesheet('a{content:"é"}') == 'a{content:"é"}'


def test_import_is_preserved_not_inlined():
    # Bundling is not supported: @import must pass through untouched
    # (and the referenced file is never read).
    code = '@import "normalize.css" layer(normalize);\n\na {\n  color: blue;\n}\n'
    expected = '@import "normalize.css" layer(normalize);a{color:#00f}'

    assert lcss.process_stylesheet(code) == expected


def test_is_idempotent():
    once = lcss.process_stylesheet("a { color: blue; margin: 0 0 0 0 }")
    assert lcss.process_stylesheet(once) == once


# --------------------------------------------------------------------------
# Parse errors
# --------------------------------------------------------------------------

@pytest.mark.parametrize(
    "code",
    [
        "something invalid",
        "* {\n  box-sizing: border-box;\n}\n\nsomething invalid\n",
        "img { display: block; } nonsense }{ non-terminated",
    ],
)
def test_parse_error(code):
    with pytest.raises(ValueError, match="Parsing failed"):
        lcss.process_stylesheet(code)


def test_parse_error_does_not_return_partial_output():
    # No error recovery: valid rules before the error must not be returned.
    code = "img { display: block; } nonsense }{ non-terminated"

    with pytest.raises(ValueError):
        lcss.process_stylesheet(code)


def test_parse_error_mentions_filename():
    with pytest.raises(ValueError, match=r"broken\.css"):
        lcss.process_stylesheet("something invalid", filename="broken.css")


def test_filename_does_not_affect_valid_output():
    code = "a { color: blue }"

    assert lcss.process_stylesheet(code, filename="site.css") == "a{color:#00f}"


def test_filename_may_be_passed_positionally():
    with pytest.raises(ValueError, match=r"pos\.css"):
        lcss.process_stylesheet("something invalid", "pos.css")


# --------------------------------------------------------------------------
# browsers_list
# --------------------------------------------------------------------------

USER_SELECT = "a{ user-select: none }"
PLAIN = "a{user-select:none}"
PREFIXED = "a{-webkit-user-select:none;user-select:none}"


@pytest.mark.parametrize("browsers_list", [None, []])
def test_no_targets_means_no_prefixing(browsers_list):
    result = lcss.process_stylesheet(USER_SELECT, browsers_list=browsers_list)
    assert result == PLAIN


def test_browsers_list_defaults_to_none():
    assert lcss.process_stylesheet(USER_SELECT) == PLAIN


@pytest.mark.parametrize("query", ["chrome 50", "safari 10"])
def test_old_browsers_get_prefixes(query):
    result = lcss.process_stylesheet(USER_SELECT, browsers_list=[query])
    assert result == PREFIXED


def test_modern_browser_gets_no_prefix():
    result = lcss.process_stylesheet(USER_SELECT, browsers_list=["chrome 128"])
    assert result == PLAIN


def test_multiple_queries_are_combined():
    # chrome 100 alone needs no prefix, but the old safari in the list does.
    result = lcss.process_stylesheet(
        USER_SELECT, browsers_list=["chrome 128", "safari 10"]
    )
    assert result == PREFIXED


def test_browsers_list_accepts_tuple():
    result = lcss.process_stylesheet(USER_SELECT, browsers_list=("chrome 50",))
    assert result == PREFIXED


def test_fallback_added_for_unsupported_color_function():
    code = "a{ color: lab(40% 56.6 39) }"

    old = lcss.process_stylesheet(code, browsers_list=["chrome 90"])
    assert old == "a{color:#b32323;color:lab(40% 56.6 39)}"

    assert lcss.process_stylesheet(code) == "a{color:lab(40% 56.6 39)}"


def test_nesting_is_lowered_for_old_browsers():
    code = ".a{ & .b { color:red } }"

    assert lcss.process_stylesheet(code, browsers_list=["chrome 90"]) == ".a .b{color:red}"
    assert lcss.process_stylesheet(code) == ".a{& .b{color:red}}"


def test_logical_shorthand_is_expanded_for_old_browsers():
    code = "a{ inset: 0 }"

    old = lcss.process_stylesheet(code, browsers_list=["chrome 80"])
    assert old == "a{top:0;bottom:0;left:0;right:0}"

    new = lcss.process_stylesheet(code, browsers_list=["chrome 100"])
    assert new == "a{inset:0}"


def test_invalid_browsers_list_query():
    with pytest.raises(ValueError, match="Invalid browsers_list"):
        lcss.process_stylesheet("a{color:red}", browsers_list=["not a real query"])


def test_browsers_list_must_be_a_list_of_strings():
    with pytest.raises(TypeError):
        lcss.process_stylesheet("a{color:red}", browsers_list="chrome 50")

    with pytest.raises(TypeError):
        lcss.process_stylesheet("a{color:red}", browsers_list=[1])


# --------------------------------------------------------------------------
# Call signature
# --------------------------------------------------------------------------

def test_code_is_positional_only():
    with pytest.raises(TypeError):
        lcss.process_stylesheet(code="a{}")


def test_code_is_required():
    with pytest.raises(TypeError):
        lcss.process_stylesheet()


@pytest.mark.parametrize("bad", [b"a{}", 123, None])
def test_code_must_be_str(bad):
    with pytest.raises(TypeError):
        lcss.process_stylesheet(bad)


@pytest.mark.parametrize("option", ["minify", "error_recovery", "parser_flags", "unused_symbols"])
def test_removed_options_are_rejected(option):
    with pytest.raises(TypeError):
        lcss.process_stylesheet("a{}", **{option: True})


# --------------------------------------------------------------------------
# color-scheme / light-dark()
# --------------------------------------------------------------------------

LIGHT_DARK_CSS = """
:root {
  color-scheme: light dark;

  --bg: light-dark(white, black);
  --fg: light-dark(black, white);
}

body {
  background-color: var(--bg);
  color: var(--fg);
}

.dark {
  color-scheme: only dark;
}

.light {
  color-scheme: only light;
}
"""


def test_color_scheme_without_only_is_unchanged():
    assert lcss.process_stylesheet("a{color-scheme:light dark}") == "a{color-scheme:light dark}"


def test_color_scheme_normal_is_unchanged():
    assert lcss.process_stylesheet("a{color-scheme:normal}") == "a{color-scheme:normal}"


@pytest.mark.xfail(
    strict=True,
    reason="lightningcss reorders `only dark` to `dark only`; the reporter expects "
    "the `only` keyword to stay first, as written",
)
@pytest.mark.parametrize("browsers_list", [None, ["chrome 128"]])
@pytest.mark.parametrize(
    "value",
    ["only dark", "only light", "only light dark"],
)
def test_color_scheme_only_keyword_stays_first(value, browsers_list):
    # `only` must precede the scheme names. Lowering of light-dark() (when
    # browsers_list is set) adds extra custom properties, so check the
    # declaration itself rather than the whole output.
    result = lcss.process_stylesheet(f"a{{color-scheme:{value}}}", browsers_list=browsers_list)

    assert f"color-scheme:{value}" in result


@pytest.mark.xfail(
    strict=True,
    reason="light-dark() is lowered to --lightningcss-light/--lightningcss-dark "
    "toggle variables; requested behavior is a plain value plus a "
    "`@media (prefers-color-scheme: dark)` override",
)
def test_light_dark_is_lowered_with_prefers_color_scheme_media_query():
    # Requested behavior: the light value is the normal declaration and the
    # dark value is set inside @media (prefers-color-scheme: dark), with no
    # --lightningcss-* helper variables in the output.
    #
    # NOTE: a plain media query cannot honor `.dark { color-scheme: only dark }`
    # (forced schemes), which is why lightningcss uses toggle variables today.
    # If this request is accepted, the forced-scheme case needs its own design.
    result = lcss.process_stylesheet(LIGHT_DARK_CSS, browsers_list=["chrome 128"])

    assert "--lightningcss" not in result
    assert "light-dark(" not in result
    assert "@media (prefers-color-scheme:dark){:root{--bg:" in result