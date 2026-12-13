import unittest

import support  # noqa: F401  (puts the skill scripts on the path)
from repeated_lists import repeated_lists, values_in


class RepeatedListTests(unittest.TestCase):
    def test_quoted_and_setting_lists_are_read_as_the_same_values(self):
        self.assertEqual(values_in("const REGIONS = ['KR', 'US', 'JP']"), {frozenset({"KR", "US", "JP"})})
        self.assertEqual(values_in('@Value("${app.regions:KR,US,JP}")'), {frozenset({"KR", "US", "JP"})})
        self.assertEqual(values_in("regions: KR, US, JP"), {frozenset({"KR", "US", "JP"})})
        self.assertEqual(values_in("pick('a', 'b')"), set())
        self.assertEqual(values_in("VERSION = 1,2,3"), set())

    def test_a_list_in_three_files_of_two_areas_is_listed_with_how_many_notes_name(self):
        files = [("api/Regions.java", ["Set.of(\"KR\", \"US\", \"JP\")"]),
                 ("api/application.yml", ["regions: KR,US,JP"]),
                 ("web/regions.js", ["x", "['JP', 'KR', 'US']"]),
                 ("web/methods.js", ["['GET', 'PUT', 'POST']"]),
                 ("web/other.js", ["['GET', 'PUT', 'POST']"])]
        rows = repeated_lists(files, "지역은 `regions.js`에 있습니다.")
        self.assertEqual(rows, [{"values": ["JP", "KR", "US"], "files_total": 3, "named_in_notes": 1,
                                 "places": ["api/Regions.java:1", "api/application.yml:1", "web/regions.js:2"]}])
        # One area repeating its own list is one place to change.
        self.assertEqual(repeated_lists(files[3:] + [("web/third.js", ["['GET', 'PUT', 'POST']"])], ""), [])


if __name__ == "__main__":
    unittest.main()
