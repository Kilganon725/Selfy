import unittest

from resume_optimizer.engine import optimize_resume


class EngineTestCase(unittest.TestCase):
    def test_optimize_resume_returns_keywords_and_markdown(self) -> None:
        payload = {
            "full_name": "张三",
            "target_role": "数据分析师",
            "job_description": "We need Python SQL data analysis and dashboard experience. Python and SQL are required.",
            "experience": "负责报表搭建\n推动数据清洗流程优化",
            "skills": "Python, SQL, Tableau",
        }

        result = optimize_resume(payload)

        self.assertIn("summary", result)
        self.assertIn("markdown", result)
        self.assertTrue(any(keyword.lower() == "python" for keyword in result["keywords"]))
        self.assertIn("# 张三", result["markdown"])
        self.assertGreaterEqual(len(result["experience"]), 2)

    def test_javascript_does_not_match_java(self) -> None:
        payload = {
            "target_role": "前端开发",
            "job_description": "Looking for JavaScript and React experience.",
            "experience": "负责页面开发",
            "skills": "JavaScript, React",
        }

        result = optimize_resume(payload)

        self.assertTrue(any(keyword == "JavaScript" for keyword in result["keywords"]))
        self.assertFalse(any(keyword == "Java" for keyword in result["keywords"]))


if __name__ == "__main__":
    unittest.main()
