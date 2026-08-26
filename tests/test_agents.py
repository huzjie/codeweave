"""智能体编排测试。"""
import unittest

from codeweave.agents.provider import get_provider, ProviderRegistry
from codeweave.agents.base import Agent
from codeweave.agents.planner import TaskPlanner
from codeweave.agents.executor import ConcurrentExecutor
from codeweave.agents.redundant import RedundantAgent
from codeweave.workspace.vfs import VirtualFileSystem


class TestProviders(unittest.TestCase):
    def test_registry(self):
        names = ProviderRegistry.names()
        self.assertIn("mock", names)
        self.assertIn("openai", names)
        self.assertIn("deepseek", names)

    def test_mock_complete(self):
        mock = get_provider("mock")
        res = Agent(mock).run("@file:src/foo.py\n实现 foo")
        self.assertTrue(res.ok)
        self.assertIn("def foo", res.text)


class TestPlanner(unittest.TestCase):
    def test_plan_rule(self):
        tp = TaskPlanner()
        tasks = tp.plan("实现一个 api 服务和 core 逻辑")
        paths = [t.path for t in tasks]
        self.assertIn("src/api.py", paths)
        self.assertIn("src/core.py", paths)


class TestExecutor(unittest.TestCase):
    def test_concurrent_execute(self):
        agents = [Agent(get_provider("mock"), name="a%d" % i) for i in range(2)]
        ex = ConcurrentExecutor(agents)
        tp = TaskPlanner()
        results = ex.execute(tp.plan("实现一个 api 服务"))
        self.assertGreater(len(results), 0)


class TestRedundant(unittest.TestCase):
    def test_redundant(self):
        agents = [Agent(get_provider("mock"), name="a%d" % i) for i in range(3)]
        red = RedundantAgent(agents)
        res = red.run("@file:src/bar.py\n实现 bar")
        self.assertTrue(res.ok)
        self.assertEqual(res.meta.get("candidates"), 3)


if __name__ == "__main__":
    unittest.main()
