#!/usr/bin/env python3
"""Unit tests for scripts/validate_skill.py (stdlib unittest only)."""
from __future__ import annotations

import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_skill as vs  # noqa: E402


def _official_citations(count: int = 10) -> str:
    return "\n".join(
        f"- Fact {i} [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_topic_{i}.htm&type=5)"
        for i in range(1, count + 1)
    )


class TempRepoTestCase(unittest.TestCase):
    """Base test case providing an isolated temporary skill repository."""

    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.root = Path(self._tmpdir.name).resolve()
        self.refs = self.root / "references"
        self.refs.mkdir()
        self.skill = self.root / "SKILL.md"
        self._patches = [
            mock.patch.object(vs, "ROOT", self.root),
            mock.patch.object(vs, "SKILL_FILE", self.skill),
            mock.patch.object(vs, "REFERENCES_DIR", self.refs),
            mock.patch.object(vs, "REPO_TERMS_FILE", self.root / ".customer-terms.txt"),
            mock.patch.object(vs, "DEFAULT_TERMS_FILES", [self.root / ".missing-default-terms.txt"]),
            mock.patch.dict(os.environ, {"BANNED_TERMS": ""}, clear=False),
        ]
        for patcher in self._patches:
            patcher.start()
        vs._ANCHOR_CACHE.clear()

    def tearDown(self) -> None:
        vs._ANCHOR_CACHE.clear()
        for patcher in reversed(self._patches):
            patcher.stop()
        self._tmpdir.cleanup()

    def write(self, rel_path: str, content: str, encoding: str = "utf-8") -> Path:
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding=encoding)
        return path

    def write_bytes(self, rel_path: str, content: bytes) -> Path:
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def make_minimal_valid_repo(self) -> None:
        self.write(
            "SKILL.md",
            "---\n"
            "name: sp-data360-mastery\n"
            "description: Expert guide to Salesforce Personalization and Data 360.\n"
            "---\n\n"
            "# Skill\n\n"
            "See [guide.md](references/guide.md) §1.\n",
        )
        self.write(
            "references/guide.md",
            "# Guide\n\n## 1. Overview\n\n" + _official_citations(10) + "\n",
        )
        self.write("README.md", "# Readme\n\n- [references/guide.md](references/guide.md)\n")
        self.write("CONTRIBUTING.md", "# Contributing\n\n- `references/guide.md`\n")
        self.write(
            ".github/ISSUE_TEMPLATE/incorrect-fact.yml",
            "options:\n  - SKILL.md\n  - references/guide.md\n",
        )


class TestFrontmatterAndSkillFile(TempRepoTestCase):
    def test_valid_frontmatter_and_yaml_block_indicators(self) -> None:
        for indicator in (">", ">-", ">+", "|", "|-", "|+", ">2", ">-2", ">2-"):
            with self.subTest(indicator=indicator):
                self.write(
                    "SKILL.md",
                    f"---\n"
                    f"name: sp-data360-mastery\n"
                    f"description: {indicator}\n"
                    f"  Expert guide to Salesforce Personalization.\n"
                    f"---\n\n# Body\n",
                )
                report = vs.Report()
                vs.check_skill_file(report)
                self.assertEqual(report.findings, [])

    def test_utf8_bom_does_not_break_frontmatter(self) -> None:
        self.write(
            "SKILL.md",
            "\ufeff---\n"
            "name: sp-data360-mastery\n"
            "description: Expert guide to Salesforce Personalization.\n"
            "---\n\n# Body\n",
        )
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.findings, [])

    def test_missing_skill_file(self) -> None:
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("SKILL.md is missing", report.findings[0][3])

    def test_missing_or_unclosed_frontmatter(self) -> None:
        self.write("SKILL.md", "# No frontmatter\n")
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("must start with", report.findings[0][3])

        self.write("SKILL.md", "---\nname: sp-data360-mastery\n")
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("not closed", report.findings[0][3])

    def test_bad_name(self) -> None:
        self.write(
            "SKILL.md",
            "---\nname: Bad_Name\ndescription: Salesforce Personalization guide.\n---\n",
        )
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("lowercase letters", report.findings[0][3])

        self.write(
            "SKILL.md",
            "---\nname: wrong-folder-name\ndescription: Salesforce Personalization guide.\n---\n",
        )
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("sp-data360-mastery", report.findings[0][3])

    def test_description_limits_and_warnings(self) -> None:
        long_desc = "Salesforce Personalization " + "a" * vs.DESCRIPTION_MAX_CHARS
        self.write("SKILL.md", f"---\nname: sp-data360-mastery\ndescription: {long_desc}\n---\n")
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn("exceeds", report.findings[0][3])

        self.write(
            "SKILL.md",
            "---\nname: sp-data360-mastery\ndescription: You should use this skill.\n"
            "disable-model-invocation: true\n---\n",
        )
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 0)
        self.assertEqual(report.count("WARN"), 3)

    def test_skill_line_limit(self) -> None:
        body = "\n".join(f"line {i}" for i in range(vs.SKILL_MAX_LINES + 5))
        self.write(
            "SKILL.md",
            "---\nname: sp-data360-mastery\n"
            "description: Guide to Salesforce Personalization.\n---\n" + body,
        )
        report = vs.Report()
        vs.check_skill_file(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertIn(f"limit {vs.SKILL_MAX_LINES}", report.findings[0][3])


class TestFencesLinksAndAnchors(TempRepoTestCase):
    def test_inline_triple_backticks_do_not_invert_fence_state(self) -> None:
        lines = [
            "```inline``` text",
            "Prose line after inline triple backticks",
            "```bash",
            "# Inside backtick fence",
            "```",
            "~~~sql",
            "SELECT 1",
            "~~~",
            "````markdown",
            "```",
            "nested backticks stay fenced",
            "```",
            "````",
            "Final prose line",
        ]
        yielded = list(vs.iter_un_fenced_lines(lines))
        self.assertEqual(
            yielded,
            [
                (1, "```inline``` text"),
                (2, "Prose line after inline triple backticks"),
                (14, "Final prose line"),
            ],
        )

    def test_inline_triple_backticks_still_checks_subsequent_broken_links(self) -> None:
        self.write(
            "README.md",
            "# Readme\n\n"
            "```foo``` and [broken1](missing1.md)\n"
            "Next line [broken2](missing2.md)\n",
        )
        report = vs.Report()
        vs.check_links(report)
        self.assertEqual(report.count("ERROR"), 2)
        messages = [f[3] for f in report.findings]
        self.assertTrue(any("missing1.md" in m for m in messages))
        self.assertTrue(any("missing2.md" in m for m in messages))

    def test_valid_and_broken_links_and_anchors(self) -> None:
        self.write(
            "references/doc.md",
            "# Title ###\n\n## Section [Link](https://example.com) ##\n\n"
            "```md\n## Fenced Heading\n```\n",
        )
        self.write(
            "README.md",
            "[ok](references/doc.md#title)\n"
            "[ok2](references/doc.md#section-link \"titled\")\n"
            "[ext](https://example.com/a_(b))\n"
            "[badfile](references/nope.md)\n"
            "[badanchor](references/doc.md#fenced-heading)\n",
        )
        report = vs.Report()
        vs.check_links(report)
        self.assertEqual(report.count("ERROR"), 2)
        messages = [f[3] for f in report.findings]
        self.assertTrue(any("broken link: references/nope.md" in m for m in messages))
        self.assertTrue(any("broken anchor: references/doc.md#fenced-heading" in m for m in messages))

    def test_duplicate_anchor_slug_collisions_and_trailing_hashes(self) -> None:
        doc = self.write(
            "references/slugs.md",
            "## Foo ##\n\n## Foo 1 ###\n\n## Foo\n\n## Foo\n",
        )
        anchors = vs.anchors_of(doc)
        self.assertEqual(anchors, {"foo", "foo-1", "foo-2", "foo-3"})

    def test_case_exact_link_matching(self) -> None:
        target = self.write("references/decisioning.md", "# Decisioning\n")
        self.assertTrue(vs.exists_case_exact(target, self.root))
        self.assertFalse(vs.exists_case_exact(self.root / "references" / "Decisioning.md", self.root))
        self.assertFalse(vs.exists_case_exact(self.root / "References" / "decisioning.md", self.root))

        self.write(
            "README.md",
            "[bad-file-case](references/Decisioning.md)\n"
            "[bad-dir-case](References/decisioning.md)\n"
            "[good-case](references/decisioning.md)\n",
        )
        report = vs.Report()
        vs.check_links(report)
        self.assertEqual(report.count("ERROR"), 2)
        messages = [f[3] for f in report.findings]
        self.assertTrue(any("references/Decisioning.md" in m for m in messages))
        self.assertTrue(any("References/decisioning.md" in m for m in messages))

    def test_link_escaping_repo_root_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as outer_dir:
            outer = Path(outer_dir).resolve()
            outside_file = outer / "secret.md"
            outside_file.write_text("# Outside\n", encoding="utf-8")
            rel_escape = os.path.relpath(outside_file, self.root)

            self.write(
                "README.md",
                f"[escape-existing]({rel_escape})\n"
                "[escape-missing](../../nonexistent-outside.md)\n",
            )
            report = vs.Report()
            vs.check_links(report)
            self.assertEqual(report.count("ERROR"), 2)
            for finding in report.findings:
                self.assertIn("escapes repository root", finding[3])

    def test_tilde_fence_with_tilde_in_info_string_does_not_invert_state(self) -> None:
        lines = [
            "Before fence",
            "~~~text ~foo",
            "# Inside tilde fence with ~ in info string",
            "[ignored](missing-inside.md)",
            "~~~",
            "After fence [real](missing-outside.md)",
        ]
        self.assertEqual(
            list(vs.iter_un_fenced_lines(lines)),
            [
                (1, "Before fence"),
                (6, "After fence [real](missing-outside.md)"),
            ],
        )

        self.write("README.md", "\n".join(lines) + "\n")
        fence_report = vs.Report()
        vs.check_fences(fence_report)
        self.assertEqual(fence_report.findings, [])

        link_report = vs.Report()
        vs.check_links(link_report)
        self.assertEqual(link_report.count("ERROR"), 1)
        self.assertIn("missing-outside.md", link_report.findings[0][3])

    def test_unclosed_code_fence_reports_error(self) -> None:
        self.write("README.md", "# Title\n\n```python\nprint(1)\n")
        self.write("references/tilde.md", "# Tilde\n\n~~~~text ~foo\nbody\n~~~\n")
        self.write("references/mismatch.md", "# Mismatch\n\n```\nbody\n~~~\n")

        report = vs.Report()
        vs.check_fences(report)
        self.assertEqual(report.count("ERROR"), 3, report.findings)
        by_file = {f[1]: (f[2], f[3]) for f in report.findings}
        self.assertEqual(by_file["README.md"][0], 3)
        self.assertIn("unclosed fenced code block", by_file["README.md"][1])
        self.assertEqual(by_file["references/tilde.md"][0], 3)
        self.assertIn("~~~~", by_file["references/tilde.md"][1])
        self.assertEqual(by_file["references/mismatch.md"][0], 3)

        # End-to-end CLI fails when an unclosed fence tries to hide later broken content.
        self.make_minimal_valid_repo()
        for leftover in ("references/tilde.md", "references/mismatch.md"):
            (self.root / leftover).unlink()
        self.write(
            "README.md",
            "# Readme\n\n- [references/guide.md](references/guide.md)\n\n"
            "```bash\n[hidden](missing.md)\n",
        )
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vs.main(["--strict"])
        self.assertEqual(rc, 1)
        self.assertIn("unclosed fenced code block", buf.getvalue())

    def test_url_encoded_relative_link_paths(self) -> None:
        target = self.write("references/my guide.md", "# My Heading\n")
        self.assertTrue(vs.exists_case_exact(target, self.root))
        self.assertFalse(vs.exists_case_exact(self.root / "references" / "My Guide.md", self.root))
        self.write(
            "README.md",
            "[ok](references/my%20guide.md)\n"
            "[ok-anchor](references/my%20guide.md#my-heading)\n"
            "[bad-case](references/My%20Guide.md)\n"
            "[escape](%2e%2e/%2e%2e/outside.md)\n",
        )
        report = vs.Report()
        vs.check_links(report)
        self.assertEqual(report.count("ERROR"), 2, report.findings)
        messages = [f[3] for f in report.findings]
        self.assertTrue(any("broken link" in m and "My%20Guide.md" in m for m in messages))
        self.assertTrue(any("escapes repository root" in m for m in messages))


class TestReferenceCoverageAndListings(TempRepoTestCase):
    def test_reference_coverage_line_ceiling_and_unlinked(self) -> None:
        self.write("SKILL.md", "---\nname: sp-data360-mastery\ndescription: SP.\n---\n")
        long_ref = "# Ref\n\n" + _official_citations(10) + "\n" + "\n".join(["x"] * vs.REFERENCE_MAX_LINES)
        self.write("references/long.md", long_ref)
        report = vs.Report()
        vs.check_reference_coverage(report)
        messages = [f[3] for f in report.findings]
        self.assertTrue(any("not linked from SKILL.md" in m for m in messages))
        self.assertTrue(any(f"limit {vs.REFERENCE_MAX_LINES}" in m for m in messages))

    def test_titled_secondary_source_and_fenced_citations(self) -> None:
        self.write("SKILL.md", "[r](references/r.md)\n")
        fenced_citations = "```markdown\n" + _official_citations(10) + "\n```\n"
        self.write(
            "references/r.md",
            "# Ref\n\n"
            + fenced_citations
            + '- Secondary titled [src](https://partnerworkshops.salesforce.com/x "Workshop")\n'
            + '- Secondary labeled [src](https://partnerworkshops.salesforce.com/y "Workshop") (workshop source)\n'
            + '- Official titled [src](https://help.salesforce.com/s/articleView?id=mktg.persnl_a.htm "Help")\n',
        )
        report = vs.Report()
        vs.check_reference_coverage(report)
        self.assertEqual(report.count("ERROR"), 0)
        warnings = [f[3] for f in report.findings if f[0] == "WARN"]
        self.assertEqual(len(warnings), 2)
        self.assertTrue(any("partnerworkshops.salesforce.com" in w for w in warnings))
        self.assertTrue(any("only 1 official" in w for w in warnings))

    def test_inline_code_citations_are_not_counted(self) -> None:
        self.write("SKILL.md", "[r](references/r.md)\n")
        inline_single = "\n".join(
            f"- Example `[src](https://help.salesforce.com/s/articleView?id=mktg.persnl_s_{i}.htm&type=5)`"
            for i in range(1, 6)
        )
        inline_double = "\n".join(
            f"- Example ``[src](https://help.salesforce.com/s/articleView?id=mktg.persnl_d_{i}.htm&type=5)``"
            for i in range(1, 6)
        )
        self.write(
            "references/r.md",
            "# Ref\n\n"
            + inline_single
            + "\n"
            + inline_double
            + "\n- Code secondary `[src](https://partnerworkshops.salesforce.com/x)`\n"
            + _official_citations(2)
            + "\n",
        )
        report = vs.Report()
        vs.check_reference_coverage(report)
        self.assertEqual(report.count("ERROR"), 0)
        warnings = [f[3] for f in report.findings if f[0] == "WARN"]
        self.assertEqual(warnings, ["only 2 official [src](url) citations"])

    def test_dot_slash_and_encoded_reference_links_normalized_in_skill_md(self) -> None:
        self.write(
            "SKILL.md",
            "---\nname: sp-data360-mastery\ndescription: Salesforce Personalization.\n---\n"
            "See [alpha](./references/alpha.md), [beta](./references/beta.md#overview), "
            "and [gamma](./references/my%20gamma.md).\n",
        )
        for name in ("alpha.md", "beta.md", "my gamma.md"):
            self.write(f"references/{name}", "# Overview\n\n" + _official_citations(10) + "\n")
        report = vs.Report()
        vs.check_reference_coverage(report)
        self.assertEqual(report.findings, [])

    def test_reference_listings_missing_file_missing_entry_and_stale_entry(self) -> None:
        self.write("references/live.md", "# Live\n")
        self.write(
            "README.md",
            "- [references/live.md](references/live.md)\n"
            "- [references/stale.md](references/stale.md)\n",
        )
        self.write("CONTRIBUTING.md", "# Missing live entry\n")
        # Intentionally omit .github/ISSUE_TEMPLATE/incorrect-fact.yml

        report = vs.Report()
        vs.check_reference_listings(report)
        messages = [(f[1], f[3]) for f in report.findings]
        self.assertIn(("README.md", "lists non-existent references/stale.md"), messages)
        self.assertIn(("CONTRIBUTING.md", "does not list references/live.md"), messages)
        self.assertTrue(
            any("incorrect-fact.yml" in path and "missing" in msg for path, msg in messages)
        )


class TestSectionReferences(TempRepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.write(
            "references/alpha.md",
            "# Alpha\n\n## 1. One\n\n### 1.1 Sub\n\n### 1.2 Sub2\n\n## 2. Two\n\n"
            "```bash\n# 99 fake heading in fence\n```\n",
        )
        self.write(
            "references/beta.md",
            "# Beta\n\n## 10. Ten\n\n## 11. Eleven\n",
        )
        self.write(
            "references/field-guide-web.md",
            "# Web\n\n## 1. Consent\n\n### 1.1 Adapter\n\n### 1.2 Handler\n",
        )
        self.write(
            "references/field-guide-data.md",
            "# Data\n\n## 1. Identity\n\n## 2. Mapping\n",
        )

    def test_valid_cross_references_and_shorthands(self) -> None:
        self.write(
            "SKILL.md",
            "See [alpha.md](references/alpha.md) §1, §2.\n"
            "Backticks `references/alpha.md` §1.1–1.2 and `alpha.md §1–2`.\n"
            "Shorthands (web §1.1–§1.2) and (data §1–2).\n"
            "Historic alpha.md §99 (since renumbered).\n",
        )
        report = vs.Report()
        vs.check_section_references(report)
        self.assertEqual(report.findings, [])

    def test_range_endpoints_without_second_section_sign(self) -> None:
        self.write(
            "SKILL.md",
            "Bad integer range: alpha.md §1–3.\n"
            "Bad dotted range: alpha.md §1.1–1.4.\n"
            "Bad fenced heading ref: alpha.md §99.\n",
        )
        report = vs.Report()
        vs.check_section_references(report)
        messages = [f[3] for f in report.findings]
        self.assertEqual(
            sorted(messages),
            [
                "alpha.md has no numbered heading §1.4",
                "alpha.md has no numbered heading §3",
                "alpha.md has no numbered heading §99",
            ],
        )

    def test_cross_bleed_prevention(self) -> None:
        self.write(
            "SKILL.md",
            "See [alpha.md](references/alpha.md) and [beta.md](references/beta.md) §10.\n"
            "See [alpha.md](references/alpha.md) and beta.md §11.\n"
            "See [beta.md](references/beta.md) and web §1.1.\n",
        )
        report = vs.Report()
        vs.check_section_references(report)
        self.assertEqual(report.findings, [])

    def test_bare_intra_file_section_refs_and_non_ref_exemption(self) -> None:
        self.write(
            "references/alpha.md",
            "# Alpha\n\n## 1. One\n\n## 2. Two\n\n"
            "Valid intra §1–2.\n"
            "Broken intra §99.\n"
            "Broken intra range §1–77.\n"
            "Valid other [beta.md](beta.md) §10 and broken intra §88.\n",
        )
        # Non-reference file bare §N should not trigger intra-file errors.
        self.write("CHANGELOG.md", "# Changelog\n\n- §99 bullet under a release note\n")
        report = vs.Report()
        vs.check_section_references(report)
        messages = sorted(f[3] for f in report.findings)
        self.assertEqual(
            messages,
            [
                "alpha.md has no numbered heading §77",
                "alpha.md has no numbered heading §88",
                "alpha.md has no numbered heading §99",
            ],
        )

    def test_shorthand_missing_sections(self) -> None:
        self.write("SKILL.md", "Bad web §9.9 and bad data §8.\n")
        report = vs.Report()
        vs.check_section_references(report)
        messages = sorted(f[3] for f in report.findings)
        self.assertEqual(
            messages,
            [
                "field-guide-data.md has no numbered heading §8",
                "field-guide-web.md has no numbered heading §9.9",
            ],
        )

    def test_link_pattern_does_not_cross_clause_or_sentence_separators(self) -> None:
        self.write(
            "references/alpha.md",
            "# Alpha\n\n## 1. One\n\n## 2. Two\n\n"
            "See [beta.md](beta.md) for context; details in §2.\n"
            "See [beta.md](beta.md) for context. Details in §2.\n"
            "Need [beta.md](beta.md)? Details in §2.\n"
            "Check [beta.md](beta.md)! Details in §2.\n"
            "Valid same-clause [beta.md](beta.md) (see §10) and [beta.md](beta.md), §11.\n"
            "Broken intra after semicolon [beta.md](beta.md) for context; details in §10.\n",
        )
        report = vs.Report()
        vs.check_section_references(report)
        self.assertEqual(report.count("ERROR"), 1, report.findings)
        self.assertEqual(report.findings[0][3], "alpha.md has no numbered heading §10")


class TestMcpCitations(TempRepoTestCase):
    def test_unlabeled_mcp_urls_including_root_htm(self) -> None:
        self.write(
            "references/guide.md",
            "# Guide\n\n"
            "Article [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers_web_campaign.htm&type=5)\n"
            "Root [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers.htm&type=5)\n"
            "Dev [src](https://developer.salesforce.com/docs/marketing/personalization/guide/overview.html)\n"
            "SP root ok [src](https://help.salesforce.com/s/articleView?id=mktg.mc_persnl.htm&type=5)\n"
            "SP topic ok [src](https://help.salesforce.com/s/articleView?id=mktg.mc_persnl_setup.htm&type=5)\n"
            "ICMP is not a label [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers_x.htm&type=5)\n",
        )
        report = vs.Report()
        vs.check_mcp_citations(report)
        self.assertEqual(report.count("ERROR"), 4)
        self.assertEqual([f[2] for f in report.findings], [3, 4, 5, 8])

    def test_h2_mcp_inherited_by_h3_and_reset_by_next_h2(self) -> None:
        self.write(
            "references/guide.md",
            "# Guide\n\n"
            "## MCP confusion traps\n\n"
            "### Cookies\n\n"
            "Inherited [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers_cookies.htm&type=5)\n\n"
            "## Regular SP section\n\n"
            "Not inherited [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers_cookies.htm&type=5)\n"
            "Same-line MCP+ ok [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers.htm&type=5)\n"
            "Full name Marketing Cloud Personalization ok "
            "[src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers.htm&type=5)\n",
        )
        report = vs.Report()
        vs.check_mcp_citations(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertEqual(report.findings[0][2], 11)

    def test_fenced_mcp_comment_does_not_exempt_prose(self) -> None:
        self.write(
            "references/guide.md",
            "# Guide\n\n"
            "```bash\n"
            "# MCP comment inside bash\n"
            "```\n\n"
            "Unlabeled [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers.htm&type=5)\n",
        )
        report = vs.Report()
        vs.check_mcp_citations(report)
        self.assertEqual(report.count("ERROR"), 1)
        self.assertEqual(report.findings[0][2], 7)

    def test_sp_vs_mcp_comparison_file_is_exempt(self) -> None:
        self.write(
            "references/sp-vs-mcp.md",
            "# Comparison\n\n"
            "Root [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers.htm&type=5)\n",
        )
        report = vs.Report()
        vs.check_mcp_citations(report)
        self.assertEqual(report.findings, [])

    def test_bare_mcp_id_without_htm_extension_and_sp_non_false_positive(self) -> None:
        self.write(
            "references/guide.md",
            "# Guide\n\n"
            "Bare amp [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers&type=5)\n"
            "Bare eol https://help.salesforce.com/s/articleView?id=mktg.mc_pers\n"
            "Bare paren [src](https://help.salesforce.com/s/articleView?id=mktg.mc_pers)\n"
            "SP amp ok [src](https://help.salesforce.com/s/articleView?id=mktg.mc_persnl&type=5)\n"
            "SP paren ok [src](https://help.salesforce.com/s/articleView?id=mktg.mc_persnl)\n",
        )
        report = vs.Report()
        vs.check_mcp_citations(report)
        self.assertEqual(report.count("ERROR"), 3, report.findings)
        self.assertEqual([f[2] for f in report.findings], [3, 4, 5])


class TestPublicationSafety(TempRepoTestCase):
    def test_secret_patterns(self) -> None:
        secrets = [
            ("GitHub token", "gh" + "p_" + "a" * 24),
            ("GitHub token", "github_" + "pat_" + "A" * 24),
            (
                "JWT / bearer token",
                "ey" + "J" + "hbGciOiJIUzI1NiJ9."
                + "ey" + "J" + "zdWIiOiIxMjM0NTYifQ."
                + "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c",
            ),
            ("AWS access key", "AK" + "IA" + "0123456789ABCDEF"),
            ("AWS temporary key", "AS" + "IA" + "0123456789ABCDEF"),
            ("Salesforce consumer key", "3MV" + "G9" + "AbCdEfGhIjKlMnOpQrStUvWx"),
            ("Slack token", "xo" + "xb-" + "1234567890-abcdefghij"),
            ("Private key", "-----BEGIN " + "RSA PRIVATE KEY-----"),
        ]
        for expected_label, token in secrets:
            with self.subTest(label=expected_label):
                self.write("notes.txt", f"value = {token}\n")
                report = vs.Report()
                vs.check_publication_safety(report, [])
                self.assertEqual(report.count("ERROR"), 1, report.findings)
                self.assertIn(expected_label, report.findings[0][3])

    def test_org_identifiers_and_allowlisted_placeholders(self) -> None:
        flagged_samples = [
            ("Data 360 tenant host", "https://" + "abcd1234-ef56-7890." + "c360a.salesforce.com/api"),
            (
                "Data 360 beacon URL",
                "https://cdn." + "c360a.salesforce.com/" + "beacon/c360a/" + "abcd1234ef56/scripts/c360a.min.js",
            ),
            ("Salesforce org ID", "org_" + "00" + "D" + "a1b2c3d4e5f6" + "_suffix"),
            ("Salesforce org ID", "00" + "D" + "a1b2c3d4e5f6AAA"),
            ("Personalization record ID", "pt_" + "9p" + "p" + "a1b2c3d4e5f6" + "_suffix"),
            ("Personalization record ID", "9p" + "b" + "a1b2c3d4e5f6AAA"),
            ("Personalization record ID", "0W" + "l" + "a1b2c3d4e5f6" + "_ui"),
            ("Salesforce tenant host", "https://acme--c." + "vf.force.com/apex/page"),
            ("Salesforce tenant host", "https://acme.us-4." + "evergage.com"),
            ("Salesforce tenant host", "https://acme.sandbox." + "my.salesforce.com"),
        ]
        for expected_label, sample in flagged_samples:
            with self.subTest(flagged=expected_label, sample=sample):
                self.write("notes.txt", sample + "\n")
                report = vs.Report()
                vs.check_publication_safety(report, [])
                self.assertGreaterEqual(report.count("ERROR"), 1, report.findings)
                self.assertTrue(any(expected_label in f[3] for f in report.findings), report.findings)

        allowed_samples = [
            "https://cdn." + "c360a.salesforce.com/cdp/schemas/250/web-connector-schema.json",
            "https://<accountName>.<instance>." + "evergage.com",
            "*." + "evergage.com",
            "00" + "D" + "X" * 12,
            "00" + "D" + "X" * 15,
            "9p" + "p" + "X" * 12,
            "9p" + "b" + "X" * 15,
            "0W" + "l" + "X" * 12,
        ]
        self.write("notes.txt", "\n".join(allowed_samples) + "\n")
        report = vs.Report()
        vs.check_publication_safety(report, [])
        self.assertEqual(report.findings, [])

    def test_email_detection_and_semver_non_false_positive(self) -> None:
        self.write(
            "notes.txt",
            "Install " + "react" + "@18.3.1 and @scope/pkg" + "@2.0.1-beta.1\n"
            "Allowed: " + "user" + "@" + "example.com\n"
            "Blocked: " + "alice" + "@" + "corp.internal.io\n",
        )
        report = vs.Report()
        vs.check_publication_safety(report, [])
        self.assertEqual(report.count("ERROR"), 1, report.findings)
        self.assertEqual(report.findings[0][2], 3)
        self.assertIn("email", report.findings[0][3])

    def test_multiword_and_single_word_banned_terms(self) -> None:
        terms_file = self.write("private-terms.txt", "# comment\nNebula Project\nZebra\n")
        for hit in (
            "Nebula Project",
            "nebula_project",
            "nebula-project",
            "NebulaProject",
            "https://www." + "nebulaproject" + ".com/home",
            "Nebula\nProject",
            "Zebra",
        ):
            with self.subTest(hit=hit):
                self.write("notes.txt", f"Text: {hit}\n")
                report = vs.Report()
                count = vs.check_publication_safety(report, [terms_file], explicit_terms_files=True)
                self.assertEqual(count, 2)
                self.assertEqual(report.count("ERROR"), 1, report.findings)

        # Single-word boundary must not trigger on unrelated English substrings.
        self.write("notes.txt", "Safe words: algebracist and unzebralike\n")
        report = vs.Report()
        vs.check_publication_safety(report, [terms_file], explicit_terms_files=True)
        self.assertEqual(report.findings, [])

    def test_explicit_missing_terms_file_and_require_terms_cli(self) -> None:
        self.make_minimal_valid_repo()

        # 1. Explicit missing --terms-file MUST error even without --require-terms.
        missing_path = self.root / "does-not-exist.txt"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vs.main(["--terms-file", str(missing_path)])
        self.assertEqual(rc, 1)
        self.assertIn("terms file not found", buf.getvalue())

        # 2. Missing default files without --require-terms succeeds cleanly.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vs.main(["--strict"])
        self.assertEqual(rc, 0, buf.getvalue())

        # 3. --require-terms with no loaded terms fails.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vs.main(["--strict", "--require-terms"])
        self.assertEqual(rc, 1)
        self.assertIn("no private customer terms loaded", buf.getvalue())

        # 4. --require-terms with BANNED_TERMS env var succeeds.
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"BANNED_TERMS": "Nebula Project"}, clear=False):
            with contextlib.redirect_stdout(buf):
                rc = vs.main(["--strict", "--require-terms"])
        self.assertEqual(rc, 0, buf.getvalue())
        self.assertIn("1 private customer term(s) checked", buf.getvalue())

    def test_explicit_terms_file_still_excludes_repo_customer_terms_file(self) -> None:
        self.make_minimal_valid_repo()
        # Repo-root .customer-terms.txt contains a matching term and a synthetic email.
        self.write(
            ".customer-terms.txt",
            "Nebula Project\n" + "secret" + "@" + "corp.internal.io\n",
        )
        with tempfile.TemporaryDirectory() as other_dir:
            external_terms = Path(other_dir) / "other-terms.txt"
            external_terms.write_text("Nebula Project\n", encoding="utf-8")

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = vs.main(["--strict", "--require-terms", "--terms-file", str(external_terms)])
            self.assertEqual(rc, 0, buf.getvalue())

            # Real leaks in other repo files are still caught while .customer-terms.txt stays excluded.
            self.write("notes.txt", "Leaked Nebula Project\n")
            report = vs.Report()
            vs.check_publication_safety(report, [external_terms], explicit_terms_files=True)
            self.assertEqual(report.count("ERROR"), 1, report.findings)
            self.assertEqual(report.findings[0][1], "notes.txt")

    def test_non_utf8_text_files_scanned_and_binary_files_skipped(self) -> None:
        token_a = ("gh" + "p_" + "b" * 24).encode("ascii")
        token_b = ("gh" + "p_" + "c" * 24).encode("ascii")
        terms_file = self.write("private-terms.txt", "Nebula Project\n")

        # Latin-1 text file with invalid UTF-8 byte 0xe9 must still be scanned for secrets and terms.
        self.write_bytes("latin1-secret.txt", b"caf\xe9 token = " + token_a + b"\n")
        self.write_bytes("latin1-term.txt", b"notes \xe9 Nebula Project\n")
        # True binary file containing NUL bytes is skipped.
        self.write_bytes("image.bin", b"\x89PNG\r\n\x1a\n\x00" + token_b)

        report = vs.Report()
        vs.check_publication_safety(report, [terms_file], explicit_terms_files=True)
        self.assertEqual(report.count("ERROR"), 2, report.findings)
        by_file = {f[1]: f[3] for f in report.findings}
        self.assertIn("GitHub token", by_file["latin1-secret.txt"])
        self.assertIn("customer or project term", by_file["latin1-term.txt"])
        self.assertNotIn("image.bin", by_file)


if __name__ == "__main__":
    unittest.main()
