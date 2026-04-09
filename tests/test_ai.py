import json
import os
import unittest
from unittest.mock import patch

from resume_optimizer.ai import optimize_resume_with_ai
from resume_optimizer.engine import parse_resume_input


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def read(self) -> bytes:
        return json.dumps(self.payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        return None


class AITestCase(unittest.TestCase):
    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key", "OPENAI_MODEL": "gpt-5-mini"}, clear=False)
    @patch("resume_optimizer.ai.request.urlopen")
    def test_optimize_resume_with_ai_parses_structured_output(self, mock_urlopen) -> None:
        mock_urlopen.return_value = FakeResponse(
            {
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {
                                "type": "output_text",
                                "text": json.dumps(
                                    {
                                        "summary": "3 年前端经验，擅长 React 与业务交付。",
                                        "keywords": ["React", "JavaScript", "TypeScript"],
                                        "experience": ["主导官网重构，提升页面一致性与交付效率。"],
                                        "projects": ["搭建活动页模板，缩短重复开发周期。"],
                                        "suggestions": ["补充量化指标。"],
                                    },
                                    ensure_ascii=False,
                                ),
                            }
                        ],
                    }
                ]
            }
        )

        result = optimize_resume_with_ai(
            parse_resume_input(
                {
                    "full_name": "张三",
                    "target_role": "前端开发",
                    "job_description": "Need React and TypeScript experience.",
                    "experience": "负责官网开发",
                    "projects": "活动页模板搭建",
                    "skills": "React, TypeScript",
                }
            )
        )

        self.assertEqual(result["mode_used"], "ai")
        self.assertEqual(result["model"], "gpt-5-mini")
        self.assertIn("React", result["keywords"])
        self.assertIn("张三", result["markdown"])
