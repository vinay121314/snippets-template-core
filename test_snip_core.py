"""Headless tests adapted from the Snippets desktop project."""
import unittest
import snip_core as core


class Fields(unittest.TestCase):
    def test_extract_is_ordered_and_deduped(self):
        t = "Hi {{Name}}, about {{Topic}} -- thanks {{Name}}"
        self.assertEqual(core.extract_fields(t), ["Name", "Topic"])

    def test_extract_none(self):
        self.assertEqual(core.extract_fields("no placeholders {here}"), [])

    def test_apply_replaces_every_occurrence(self):
        t = "Hi {{Name}}, bye {{Name}}"
        self.assertEqual(core.apply_fields(t, {"Name": "Sam"}), "Hi Sam, bye Sam")

    def test_dropdown_spec_parsed(self):
        specs = core.extract_field_specs("Log in to {{Portal|Alpha,Beta,Gamma}} now")
        self.assertEqual(specs, [("Portal", ["Alpha", "Beta", "Gamma"])])

    def test_plain_field_has_no_choices(self):
        self.assertEqual(core.extract_field_specs("Hi {{Name}}"), [("Name", [])])

    def test_apply_replaces_whole_dropdown_placeholder(self):
        t = "Use {{Portal|Alpha,Beta}} today"
        self.assertEqual(core.apply_fields(t, {"Portal": "Beta"}), "Use Beta today")

    def test_mixed_fields_keep_order(self):
        self.assertEqual(core.extract_fields("{{Name}} on {{Portal|A,B}} re {{Name}}"),
                         ["Name", "Portal"])

    def test_empty_option_list_degrades_to_free_text(self):
        self.assertEqual(core.extract_field_specs("{{Thing|}}"), [("Thing", [])])

    def test_unfilled_placeholder_is_left_intact(self):
        self.assertEqual(core.apply_fields("{{A}} {{B|x,y}}", {"A": "1"}), "1 {{B|x,y}}")

    def test_single_brace_tokens_are_not_fields(self):
        # {date}/{time}/{clip} are a separate mechanism and must not be picked up
        self.assertEqual(core.extract_fields("today is {date}"), [])


class BalanceSplit(unittest.TestCase):
    """Splitting at $| must leave BOTH halves valid markdown, or the pasted
    result shows literal ** characters."""

    def test_bold_split_closes_and_drops_orphan_closer(self):
        b, a = core._balance_split("hey **I know, ", "**\n1. item")
        self.assertTrue(b.endswith("** "), b)          # closed BEFORE trailing space
        self.assertFalse(a.startswith("**"), a)        # orphaned closer removed

    def test_code_span_split(self):
        b, a = core._balance_split("run `npm ", "install`")
        self.assertEqual(b.count("`") % 2, 0)
        self.assertEqual(a.count("`") % 2, 0)

    def test_balanced_input_is_untouched(self):
        b, a = core._balance_split("**bold** then ", " more text")
        self.assertEqual((b, a), ("**bold** then ", " more text"))

    def test_italic_not_confused_by_bold(self):
        b, a = core._balance_split("**done** and *open ", "close* end")
        self.assertEqual(b.replace("**", "").count("*") % 2, 0)


class UndoMatching(unittest.TestCase):
    def test_exact(self):
        self.assertTrue(core.matches_pasted("abcdef", "abcdef"))
    def test_character_missing_from_the_middle(self):
        # the caret sits at $| mid-text, so backspace deletes from the middle
        self.assertTrue(core.matches_pasted("abdef", "abcdef"))
    def test_character_missing_from_the_end(self):
        self.assertTrue(core.matches_pasted("abcde", "abcdef"))
    def test_rejects_different_content(self):
        self.assertFalse(core.matches_pasted("xyzzy1", "abcdef"))
    def test_rejects_too_much_missing(self):
        self.assertFalse(core.matches_pasted("ab", "abcdef"))
    def test_rejects_empty(self):
        self.assertFalse(core.matches_pasted("", "abcdef"))
    def test_squash_ignores_spacing_nbsp_and_punctuation(self):
        self.assertEqual(core._squash("1. Log in.\u00a0"), "1Login")
        # a source bullet '-' and a rendered bullet '\uu2022' must compare equal
        self.assertEqual(core._squash("- Log  in"), core._squash("\u2022 Log in"))


class DuplicateTriggers(unittest.TestCase):
    def test_reports_conflict_with_owning_label(self):
        t, owner = core._find_duplicate_trigger(
            [{"triggers": [":a"], "label": "First"}, {"triggers": [":a"], "label": "Second"}])
        self.assertEqual((t, owner), (":a", "First"))

    def test_clean_set_reports_nothing(self):
        self.assertEqual(core._find_duplicate_trigger(
            [{"triggers": [":a"]}, {"triggers": [":b"]}]), (None, None))

    def test_case_sensitive_like_the_runtime_matcher(self):
        self.assertEqual(core._find_duplicate_trigger(
            [{"triggers": [":a"]}, {"triggers": [":A"]}]), (None, None))
