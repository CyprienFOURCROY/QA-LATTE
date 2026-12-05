"""Step 3 of the fork: deterministic question generation (question_from_plan.py).

- exact expected questions on toy tables, including plans where step order
  matters (a limit followed by other steps);
- on real MxFLS plans (one per bias): the question names every filter value
  and column the plan uses, no internal code leaks, and the result is
  deterministic;
- columns whose codebook meaning is not unique in their table are rejected.

Run from the repo root:
    python3 -m unittest discover -s tests
"""

import json
import re
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from src.model.QA_LATTE.QueryGeneration.SQL_TYPE_ALONE import (  # noqa: E402
    PlanSemanticError,
    QuestionCoverageError,
    TableCatalog,
    TableMetadata,
    execute_plan,
    infer_plan_schema,
    load_table_metadata,
    verbalize_plan,
)
from fixtures.mxfls_plans import PLANS  # noqa: E402
from test_plan_semantics import (  # noqa: E402
    STATE_LABELS,
    filter_node,
    groupby,
    join,
    plan,
    scan,
    toy_tables,
)


def unit(singular, plural, key):
    return TableMetadata.model_validate(
        {"row_unit": {"singular": singular, "plural": plural}, "row_key": [key]}
    )


def toy_catalog() -> TableCatalog:
    tables = toy_tables()
    tables["people"].loc[3, "state"] = float("nan")  # one person with no recorded state
    return TableCatalog(
        tables=tables,
        codebooks={
            "people": {
                "person_id": {"meaning": "Person ID"},
                "household_id": {"meaning": "Household ID"},
                "age": {"meaning": "Age"},
                "state": {"meaning": "State", "values_label": {**STATE_LABELS, "DK": "8"}},
                "name": {"meaning": "Name"},
            },
            "households": {
                "household_id": {"meaning": "Household ID"},
                "state": {"meaning": "State", "values_label": STATE_LABELS},
                "income": {"meaning": "Monthly income"},
            },
        },
        metadata={
            "people": unit("person", "people", "person_id"),
            "households": unit("household", "households", "household_id"),
        },
    )


def sort(node_id, input_id, by, ascending=False):
    return {"id": node_id, "operation": "sort", "input": input_id, "by": by, "ascending": ascending}


def limit(node_id, input_id, n):
    return {"id": node_id, "operation": "limit", "input": input_id, "n": n}


TOY_CASES = {
    "nested_aggregation": (
        plan(
            scan("n1", "people"),
            groupby("n2", "n1", ["household_id"], "age", "max", "oldest_age"),
            groupby("n3", "n2", [], "oldest_age", "mean", "avg_oldest_age"),
        ),
        'What is the average, across households with at least one person, of '
        'the maximum "Age" among their people?',
    ),
    "having_sort_limit_and_missing_key": (
        plan(
            scan("n1", "people"),
            groupby("n2", "n1", ["state"], "person_id", "count", "n_people"),
            filter_node("n3", "n2", "n_people", ">=", 2),
            sort("n4", "n3", "n_people"),
            limit("n5", "n4", 1),
        ),
        'Which value of "State" with at least 2 people has the highest number '
        'of people? (people with a missing "State" are left out) For each, also '
        'give that number.',
    ),
    "not_equal_includes_other_codes_and_missing": (
        plan(
            scan("n1", "people"),
            filter_node("n2", "n1", "state", "!=", 1),
            {"id": "n3", "operation": "select", "input": "n2", "columns": ["name"]},
        ),
        'List the people whose "State" is not "North" (that is, "South", "DK", '
        'or missing). For each, give "Name".',
    ),
    "join_attributes_belong_to_the_other_unit": (
        plan(
            scan("n1", "people"),
            scan("n2", "households"),
            join("n3", "n1", "n2"),
            filter_node("n4", "n3", "income", ">", 150),
            groupby("n5", "n4", ["households.state"], "age", "mean", "avg_age"),
        ),
        'Consider the people linked to a household whose "Monthly income" is '
        'greater than 150. For each value of the household\'s "State" occurring '
        'among these people, what is the average "Age" of these people?',
    ),
    # Step order matters after a limit: each case below used to be phrased as
    # if the steps commuted.
    "limit_then_filter": (
        plan(scan("n1", "people"), limit("n2", "n1", 2), filter_node("n3", "n2", "age", ">", 18)),
        'Out of the first 2 people (in the original order of the data), list '
        'those whose "Age" is greater than 18. Give all their recorded information.',
    ),
    "limit_then_sort": (
        plan(scan("n1", "people"), limit("n2", "n1", 2), sort("n3", "n2", "age")),
        'Out of the first 2 people (in the original order of the data), list '
        'them, from the highest to the lowest "Age". Give all their recorded information.',
    ),
    "limit_then_limit": (
        plan(scan("n1", "people"), limit("n2", "n1", 1), limit("n3", "n2", 3)),
        'Out of the first person (in the original order of the data), list the '
        'first 3 of them, in the original order of the data. Give all their '
        'recorded information.',
    ),
    "top_n_then_filter": (
        plan(
            scan("n1", "people"),
            sort("n2", "n1", "age"),
            limit("n3", "n2", 3),
            filter_node("n4", "n3", "state", "=", 2),
        ),
        # The rows keep the order of the sort, so the question says so.
        'Out of the 3 people with the highest "Age", list those whose "State" '
        'is "South", from the highest to the lowest "Age". Give all their '
        'recorded information.',
    ),
}


class ToyQuestionTest(unittest.TestCase):
    def test_expected_questions(self):
        for name, (query_plan, expected) in TOY_CASES.items():
            with self.subTest(case=name):
                self.assertEqual(verbalize_plan(query_plan, toy_catalog()), expected)

    def test_grouping_a_set_by_its_own_key_keeps_its_filters(self):
        # Regression: grouping filtered people by person (one group per
        # person) used to drop "Age is at least 18" from the question.
        query_plan = plan(
            scan("n1", "people"),
            filter_node("n2", "n1", "age", ">=", 18),
            groupby("n3", "n2", ["person_id"], "name", "count", "n_names"),
            scan("n4", "people"),
            filter_node("n5", "n4", "state", "=", 2),
            {"id": "n6", "operation": "semi_join", "left_input": "n5", "right_input": "n3",
             "left_on": "person_id", "right_on": "person_id"},
            {"id": "n7", "operation": "select", "input": "n6", "columns": ["name"]},
        )
        self.assertEqual(
            verbalize_plan(query_plan, toy_catalog()),
            'List the people whose "State" is "South" and whose "Age" is at least 18. '
            'For each, give "Name".',
        )

    def test_left_join_keeps_unmatched_rows_and_says_so(self):
        def joined(how):
            return plan(
                scan("n1", "households"), scan("n2", "people"),
                groupby("n3", "n2", ["household_id"], "person_id", "count", "n_people"),
                {"id": "n4", "operation": "join", "left_input": "n1", "right_input": "n3",
                 "left_on": "household_id", "right_on": "household_id", "join_type": how},
            )
        self.assertEqual(
            verbalize_plan(joined("left"), toy_catalog()),
            "List the households (those without a match are kept, with no value "
            "for number of people per household). Give all their recorded information.",
        )
        self.assertEqual(
            verbalize_plan(joined("inner"), toy_catalog()),
            "List the households with at least one person. Give all their recorded information.",
        )

    def test_missing_value_notes_only_when_the_data_has_missing_values(self):
        query_plan = plan(scan("n1", "households"), filter_node("n2", "n1", "state", "!=", 1))
        question = verbalize_plan(query_plan, toy_catalog())
        self.assertIn('(that is, "South")', question)
        self.assertNotIn("missing", question)

    def test_unknown_row_unit_is_an_error(self):
        catalog = toy_catalog()
        catalog.metadata.pop("people")
        with self.assertRaisesRegex(ValueError, "table_metadata.json"):
            verbalize_plan(plan(scan("n1", "people")), catalog)


class ColumnNameTest(unittest.TestCase):
    def catalog(self) -> TableCatalog:
        tables = {
            "savings": pd.DataFrame(
                {
                    "hh": ["a", "b"],
                    "bank": [1.0, None],     # option columns of one question
                    "coop": [None, 2.0],
                    "small": [1.0, 3.0],     # same meaning, no way to tell apart
                    "large": [3.0, 1.0],
                }
            )
        }
        codebooks = {
            "savings": {
                "hh": {"meaning": "Household ID"},
                "bank": {"meaning": "Where saved", "values_label": {"Bank": "1"}},
                "coop": {"meaning": "Where saved", "values_label": {"Cooperative": "2"}},
                "small": {"meaning": "More/less?", "values_label": {"More": "1", "Less": "3"}},
                "large": {"meaning": "More/less?", "values_label": {"More": "1", "Less": "3"}},
            }
        }
        return TableCatalog(tables, codebooks, {"savings": unit("household", "households", "hh")})

    def test_single_label_option_columns_get_unique_names(self):
        catalog = self.catalog()
        self.assertEqual(catalog.display_name("savings", "bank"), "Where saved: Bank")
        self.assertEqual(catalog.display_name("savings", "coop"), "Where saved: Cooperative")

    def test_columns_with_a_shared_meaning_are_rejected(self):
        catalog = self.catalog()
        self.assertIsNone(catalog.display_name("savings", "small"))
        with self.assertRaises(PlanSemanticError) as ctx:
            infer_plan_schema(plan(scan("n1", "savings"), filter_node("n2", "n1", "small", "=", 1)), catalog)
        self.assertEqual([i.code for i in ctx.exception.issues], ["ambiguous_meaning"])
        self.assertIn("large", str(ctx.exception))


class CountPerKeyJoinMeanTest(unittest.TestCase):
    """Pattern: filter a table, count its rows per household, join the count
    back onto household rows, average it. The average must say what was
    counted, with its filter and its grouping key (it used to read
    "the average number of such households of these households")."""

    def toy_plan(self):
        return plan(
            scan("n1", "people"),
            filter_node("n2", "n1", "age", ">=", 18),
            groupby("n3", "n2", ["household_id"], "person_id", "count", "adult_count"),
            scan("n4", "households"),
            join("n5", "n4", "n3"),
            groupby("n6", "n5", ["households.state"], "adult_count", "mean", "mean_adult_count"),
        )

    def test_toy_text_names_what_was_counted(self):
        self.assertEqual(
            verbalize_plan(self.toy_plan(), toy_catalog()),
            'Consider the households with at least one person whose "Age" is at '
            'least 18. For each value of "State" occurring among these households, '
            'what is the average number of people whose "Age" is at least 18 per '
            'household of these households?',
        )

    def test_constant_metric_is_flagged(self):
        # One adult per toy household: the average is 1.0 for every state.
        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(self.toy_plan(), toy_catalog())
        self.assertEqual([(i.category, i.code) for i in ctx.exception.issues], [("quality", "constant_metric")])
        self.assertIn("mean_adult_count", str(ctx.exception))


class DegenerateCountTest(unittest.TestCase):
    """A count grouped by a table's own row key is always 1."""

    def counted(self, *after):
        return plan(
            scan("n1", "people"),
            groupby("n2", "n1", ["person_id"], "name", "count", "n_names"),
            *after,
        )

    def test_rejected_when_the_count_is_in_the_answer(self):
        with self.assertRaises(PlanSemanticError) as ctx:
            infer_plan_schema(self.counted(), toy_catalog())
        self.assertEqual([(i.category, i.code) for i in ctx.exception.issues], [("quality", "degenerate_count")])

    def test_rejected_when_the_count_is_aggregated_again(self):
        with self.assertRaises(PlanSemanticError):
            infer_plan_schema(self.counted(groupby("n3", "n2", [], "n_names", "mean", "avg_names")), toy_catalog())

    def test_allowed_when_it_only_builds_one_row_per_entity(self):
        infer_plan_schema(
            self.counted(
                scan("n3", "people"),
                {"id": "n4", "operation": "semi_join", "left_input": "n3", "right_input": "n2",
                 "left_on": "person_id", "right_on": "person_id"},
            ),
            toy_catalog(),
        )


def fixture_question(name: str) -> str:
    """Question for a stored MxFLS plan in tests/fixtures, on the real data."""
    query_plan = json.loads((ROOT / "tests" / "fixtures" / name).read_text())
    names = sorted({n["table"] for n in query_plan["nodes"] if n["operation"] == "scan"})
    data_dir = ROOT / "raw_data" / "hh09dta_b2"
    catalog = TableCatalog(
        tables={t: pd.read_stata(data_dir / f"{t}.dta") for t in names},
        codebooks={
            t: json.loads((data_dir / "codebook_json" / f"{t}_enriched_with_missing_values.json").read_text())
            for t in names
        },
        metadata=load_table_metadata(data_dir / "table_metadata.json"),
    )
    return verbalize_plan(query_plan, catalog)


# Ranking words of a sort/top-n, and words an aggregation must never collide with.
EXTREMES = {"highest", "lowest", "largest", "smallest"}
REPEATED_WORD = re.compile(r"\b(\w+)\s+\1\b", re.I)
AGGREGATION_WORDS = {"sum": "total", "mean": "average", "min": "minimum", "max": "maximum", "count": "number"}


class NestedExtremeTest(unittest.TestCase):
    """Top-n over a nested aggregation (query_000019): the aggregation keeps
    its own word ("maximum"), independent of the ranking word ("highest"),
    and the inner value is said to be per household."""

    @staticmethod
    def top_n(inner="sum", outer="max", ascending=False):
        # per-household value -> one row per household -> per-state aggregate -> top 2
        return plan(
            scan("n1", "people"),
            groupby("n2", "n1", ["household_id"], "age", inner, "hh_value"),
            scan("n3", "households"),
            join("n4", "n3", "n2"),
            groupby("n5", "n4", ["households.state", "households.household_id"], "hh_value", "sum", "hh_total"),
            groupby("n6", "n5", ["households.state"], "hh_total", outer, "state_value"),
            sort("n7", "n6", "state_value", ascending),
            limit("n8", "n7", 2),
        )

    def test_max_under_descending_top_n(self):
        self.assertEqual(
            verbalize_plan(self.top_n(), toy_catalog()),
            'Consider the households with at least one person. Which 2 values of '
            '"State" occurring among these households have the highest maximum, '
            "across these households, of the household's total \"Age\" of people? "
            "For each, also give that maximum.",
        )

    def test_every_ranking_and_aggregation_combination(self):
        catalog = toy_catalog()
        for ascending in (False, True):
            extreme = "lowest" if ascending else "highest"
            for outer, word in AGGREGATION_WORDS.items():
                for inner in AGGREGATION_WORDS:
                    with self.subTest(ranking=extreme, outer=outer, inner=inner):
                        question = verbalize_plan(self.top_n(inner, outer, ascending), catalog)
                        self.assertIsNone(REPEATED_WORD.search(question), question)
                        for a in EXTREMES:
                            for b in EXTREMES:
                                self.assertNotIn(f"{a} {b}", question)
                        self.assertIn(f"the {extreme} {word}", question)
                        self.assertNotRegex(question, r"household's .* per household")

    def test_query_000019(self):
        self.assertEqual(
            fixture_question("query_000019_plan.json"),
            'Consider the households whose "Last 12 months HHM produce/sell egg" is '
            '"Yes" and for which the answer to "HHM owns poultry?" is "Yes". Which 5 '
            'values of "State" occurring among these households have the highest '
            "maximum, across these households, of the household's total \"Last month "
            'quantity sold: eggs" (missing values count as 0)? For each, also give '
            'that maximum.',
        )


class ScalarScopeTest(unittest.TestCase):
    """HAVING + scalar subquery (query_000016): when the average is computed
    before a sibling filter, the question says so; only then."""

    @staticmethod
    def having(average_after_filter=False):
        return plan(
            scan("n1", "people"),
            groupby("n2", "n1", ["state"], "person_id", "count", "n_people"),
            filter_node("n3", "n2", "n_people", ">=", 2),
            groupby("n4", "n3" if average_after_filter else "n2", [], "n_people", "mean", "avg_people"),
            {"id": "n5", "operation": "scalar_filter", "input": "n3", "column": "n_people",
             "operator": ">", "scalar_input": "n4", "scalar_column": "avg_people"},
        )

    def test_average_before_the_filter_is_explicit(self):
        self.assertEqual(
            verbalize_plan(self.having(), toy_catalog()),
            'For each value of "State" (people with a missing "State" are left out), '
            'what is the number of people? Only include those with at least 2 people '
            'and whose number of people is greater than the average, computed over all '
            'values of "State" (before applying the "with at least 2 people" '
            'condition), of the number of their people.',
        )

    def test_no_clarification_when_the_scopes_are_the_same(self):
        question = verbalize_plan(self.having(average_after_filter=True), toy_catalog())
        self.assertNotIn("before applying", question)
        self.assertIn('the average, across values of "State" with at least 2 people, of', question)

    def test_query_000016(self):
        self.assertEqual(
            fixture_question("query_000016_plan.json"),
            'Consider the households whose "Last 12 months HHM produce/sell fattening '
            'animals" is "Yes". For each value of "State" occurring among these '
            'households, what is the number of these households? Only include those '
            'with at least 5 such households and whose number of such households is '
            'greater than the average, computed over all values of "State" occurring '
            'among these households (before applying the "with at least 5 such '
            'households" condition), of the number of their households. List them '
            'from the highest to the lowest number of such households.',
        )


class QuestionFixes3Test(unittest.TestCase):
    """Question fix 3: a repeated row description is factored on its parts,
    not by text replacement (bugs 1 and 2), and every output column is asked
    for (bug 3), which verbalize_plan now enforces (QuestionCoverageError)."""

    @staticmethod
    def adults_by_state(*tail):
        # scan -> filter -> groupby state: n_people = count, avg_age = mean -> ...
        return plan(
            scan("n1", "people"),
            filter_node("n2", "n1", "age", ">=", 18),
            {"id": "n3", "operation": "groupby", "input": "n2", "by": ["state"], "aggregations": [
                {"column": "person_id", "function": "count", "alias": "n_people"},
                {"column": "age", "function": "mean", "alias": "avg_age"},
            ]},
            *tail,
        )

    def test_number_before_repeated_description(self):
        # Bug 1: "with at least 2 these people".
        question = verbalize_plan(
            self.adults_by_state(
                filter_node("n4", "n3", "n_people", ">=", 2),
                sort("n5", "n4", "avg_age"),
                limit("n6", "n5", 3),
            ),
            toy_catalog(),
        )
        self.assertEqual(
            question,
            'Consider the people whose "Age" is at least 18. Which 3 values of "State" '
            'occurring among these people with at least 2 of these people have the '
            'highest average "Age" of these people? (people with a missing "State" are '
            'left out) For each, also give that average, and the number of these people.',
        )
        self.assertNotRegex(question, r"\d these ")

    def test_and_between_two_measures_is_kept(self):
        # Bug 2: "the number of these people the average ..." (the "and" was eaten).
        self.assertEqual(
            verbalize_plan(self.adults_by_state(), toy_catalog()),
            'Consider the people whose "Age" is at least 18. For each value of "State" '
            'occurring among these people (people with a missing "State" are left out), '
            'what is the number of these people and the average "Age" of these people?',
        )

    def test_ranked_measure_is_asked_for(self):
        # Bug 3: "have the highest average X" ranks by X but did not ask for it.
        query_plan = plan(
            scan("n1", "people"),
            filter_node("n2", "n1", "age", ">=", 18),
            groupby("n3", "n2", ["state"], "age", "mean", "avg_age"),
            sort("n4", "n3", "avg_age"),
            limit("n5", "n4", 3),
        )
        self.assertEqual(
            verbalize_plan(query_plan, toy_catalog()),
            'Consider the people whose "Age" is at least 18. Which 3 values of "State" '
            'occurring among these people have the highest average "Age" of these '
            'people? (people with a missing "State" are left out) For each, also give '
            'that average.',
        )

    def test_unasked_output_column_is_an_error(self):
        # "For each household, what is the average income?" would not ask for
        # the household's State, an output column of this plan.
        query_plan = plan(
            scan("n1", "households"),
            groupby("n2", "n1", ["household_id", "state"], "income", "mean", "avg_income"),
        )
        with self.assertRaisesRegex(QuestionCoverageError, r"\['state'\]"):
            verbalize_plan(query_plan, toy_catalog())

    def test_v3_query_000003(self):
        self.assertEqual(
            fixture_question("query_v3_000003_plan.json"),
            'Consider the households whose "HHM owns/shares non-ag business" is "Yes" '
            'and whose "Last 12 months HHM produce/sell dairy food" is "Yes". Which 10 '
            'values of "State" occurring among these households whose average "Age '
            'Interviewed" is greater than the average "Age Interviewed" (computed over '
            'all these households) have the highest average "Age Interviewed" of these '
            'households? For each, also give that average.',
        )

    def test_v3_query_000032_scalar_scope_through_joins(self):
        # The average is over all Oaxaca households (n2); the compared set is
        # reached through two joins, then filtered further. Without the note,
        # "all these households" reads as the filtered list.
        self.assertEqual(
            fixture_question("query_v3_000032_plan.json"),
            'Consider the households whose "State" is "Oaxaca". List these households '
            'whose "HHM use a plot/land for showing/farming/vegetable" is "Yes" and whose '
            '"Which type of institution HHM have savings: Bank" is "Bank" and whose "Age '
            'Interviewed" is greater than the average "Age Interviewed" (computed over all '
            'these households, before keeping only those whose "HHM use a plot/land for '
            'showing/farming/vegetable" is "Yes" and whose "Which type of institution HHM '
            'have savings: Bank" is "Bank"). For each, give "Household ID", "Age '
            'Interviewed", "State", "HHM use a plot/land for showing/farming/vegetable", '
            'and "Which type of institution HHM have savings: Bank".',
        )

    def test_left_join_note_skips_unnameable_columns(self):
        # The left-join note names example columns of the unmatched side; ii_se
        # starts with se02aa_1, whose codebook meaning is shared (no name).
        # It crashed the question (generation 2026-12-04, seed 2325955910).
        self.assertEqual(
            fixture_question("query_left_join_unnameable_plan.json"),
            'Consider the households whose "Last 5 years HH: lost viv/neg natural '
            'disaster" is "Yes" and whose "How much money has the household paid in '
            'the last 12 months" is "Value". Which 5 values of "State" occurring among '
            'these households have the highest average "Value money paid in pesos last '
            '12 months" of these households (ignoring missing values)? For each, also '
            'give that average.',
        )

    def test_v3_query_000011(self):
        self.assertEqual(
            fixture_question("query_v3_000011_plan.json"),
            'Consider the households whose "Last 12 months HHM produce/sell dairy food" '
            'is "Yes". Which 5 values of "State" occurring among these households for '
            'which the maximum "Value living house" of these households (ignoring '
            'missing values) is greater than 500000 and for which the average "Age '
            'Interviewed" of these households is greater than 35 and with at least 10 '
            'of these households have the highest average "Age Interviewed" of these '
            'households? For each, also give that average, and the maximum "Value '
            'living house" of these households (ignoring missing values) and number of '
            'these households.',
        )


class MxflsQuestionTest(unittest.TestCase):
    """The same checks on real plans, tables, codebooks and row units."""

    @classmethod
    def setUpClass(cls):
        data_dir = ROOT / "raw_data" / "hh09dta_b2"
        names = sorted({n["table"] for p in PLANS.values() for n in p["nodes"] if n["operation"] == "scan"})
        cls.catalog = TableCatalog(
            tables={t: pd.read_stata(data_dir / f"{t}.dta") for t in names},
            codebooks={
                t: json.loads((data_dir / "codebook_json" / f"{t}_enriched_with_missing_values.json").read_text())
                for t in names
            },
            metadata=load_table_metadata(data_dir / "table_metadata.json"),
        )

    def test_plans_are_valid(self):
        for name, query_plan in PLANS.items():
            with self.subTest(plan=name):
                infer_plan_schema(query_plan, self.catalog)

    def test_question_names_every_value_and_column_used(self):
        for name, query_plan in PLANS.items():
            question = verbalize_plan(query_plan, self.catalog)
            schema = infer_plan_schema(query_plan, self.catalog)
            for node in query_plan["nodes"]:
                if node["operation"] != "filter":
                    continue
                for i, condition in enumerate(node["conditions"]):
                    column = schema.nodes[node["input"]].column(condition["column"])
                    with self.subTest(plan=name, node=node["id"], condition=i):
                        if column.is_raw:
                            name_text = self.catalog.display_name(column.table, column.source_column)
                            self.assertIn(f'"{name_text}"', question)
                            labels = self.catalog.codebook_entry(column.table, column.source_column).get("values_label", {})
                            values = condition["value"] if isinstance(condition["value"], list) else [condition["value"]]
                            by_code = {float(code): label for label, code in labels.items()}
                            for value in values:
                                expected = by_code.get(float(value))
                                self.assertIn(f'"{expected}"' if expected else str(value), question)
                        else:
                            self.assertIn(str(condition["value"]), question)

    def test_no_internal_codes_leak(self):
        for name, query_plan in PLANS.items():
            tables = {n["table"] for n in query_plan["nodes"] if n["operation"] == "scan"}
            codes = set(tables)
            for table in tables:
                codes |= {str(c) for c in self.catalog.tables[table].columns}
            for node in query_plan["nodes"]:
                codes |= {a["alias"] for a in node.get("aggregations", [])}

            question = verbalize_plan(query_plan, self.catalog)
            with self.subTest(plan=name):
                self.assertIsNone(re.search(r"\bn\d+\b", question), "node id in question")
                leaked = {c for c in codes if re.search(rf"(?<![\w.]){re.escape(c)}(?![\w.])", question)}
                self.assertEqual(leaked, set(), question)

    def test_deterministic(self):
        for name, query_plan in PLANS.items():
            with self.subTest(plan=name):
                self.assertEqual(
                    verbalize_plan(query_plan, self.catalog),
                    verbalize_plan(json.loads(json.dumps(query_plan)), self.catalog),
                )

    def test_query_000022_names_the_counted_persons(self):
        # The benchmark item where gpt-5 averaged household counts (6.5)
        # instead of the per-household count of adults (1.0).
        query_plan = json.loads((ROOT / "tests" / "fixtures" / "query_000022_plan.json").read_text())
        names = sorted({n["table"] for n in query_plan["nodes"] if n["operation"] == "scan"})
        data_dir = ROOT / "raw_data" / "hh09dta_b2"
        catalog = TableCatalog(
            tables={t: pd.read_stata(data_dir / f"{t}.dta") for t in names},
            codebooks={
                t: json.loads((data_dir / "codebook_json" / f"{t}_enriched_with_missing_values.json").read_text())
                for t in names
            },
            metadata=load_table_metadata(data_dir / "table_metadata.json"),
        )
        question = verbalize_plan(query_plan, catalog)
        self.assertIn(
            'the average number of interviewed persons whose "Age Interviewed" is '
            "at least 18 per household",
            question,
        )
        self.assertNotIn("number of such", question)

        with self.assertRaises(PlanSemanticError) as ctx:
            execute_plan(query_plan, catalog)
        self.assertIn("quality:constant_metric", [f"{i.category}:{i.code}" for i in ctx.exception.issues])

    def test_expected_questions(self):
        expected = {
            "having": (
                'Consider the households for which the answer to "Do you know '
                'family/friend who has been robbed house/business in the last 5 '
                'years?" is "Yes". For each value of "State" occurring among these '
                'households, what is the number of these households? Only include '
                'those with at least 5 such households. List them from the highest '
                'to the lowest number of such households.'
            ),
            "nested_aggregation": (
                'Which 5 values of "State" have the highest average, across households '
                'with at least one crime incident, of the number of their crime incidents? '
                'For each, also give that average.'
            ),
            "anti_join + != + limit": (
                'List the first 10 households for which the answer to "Leave lights on '
                'as a security method?" is not "Yes" (that is, "No", "NA", or missing) '
                'and that have no crime incident, in the original order of the data. '
                'For each, give "Household ID" and "Feel safe at home?".'
            ),
        }
        for name, text in expected.items():
            with self.subTest(plan=name):
                self.assertEqual(verbalize_plan(PLANS[name], self.catalog), text)


if __name__ == "__main__":
    unittest.main()
