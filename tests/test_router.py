import unittest

from friday.providers import Provider, ProviderError
from friday.router import Friday, classify


class Fake(Provider):
    def __init__(self, name, answer="", fail=False, local=False, up=True):
        self.name, self.label, self.local = name, name, local
        self.answer, self.fail, self.up, self.calls = answer, fail, up, 0

    def available(self):
        return self.up

    def chat(self, messages, system):
        self.calls += 1
        if self.fail:
            raise ProviderError(f"{self.name} down")
        return self.answer or f"{self.name} says hi"


def make(**providers):
    return Friday(providers, "system")


class RouterTests(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(classify("fix this python bug"), "code")
        self.assertEqual(classify("compare these two laptops for me please"), "research")
        self.assertEqual(classify("write a poem about rain"), "creative")
        self.assertEqual(classify("hi"), "quick")

    def test_code_goes_to_claude(self):
        f = make(claude=Fake("claude"), gemini=Fake("gemini"), local=Fake("local", local=True))
        self.assertEqual(f.ask("debug this function").provider, "claude")

    def test_quick_goes_local(self):
        f = make(claude=Fake("claude"), local=Fake("local", local=True))
        self.assertEqual(f.ask("hello").provider, "local")

    def test_fallback(self):
        f = make(claude=Fake("claude", fail=True), openai=Fake("openai"))
        r = f.ask("debug this function")
        self.assertEqual(r.provider, "openai")
        self.assertTrue(any("claude" in n for n in r.notes))

    def test_private_mode_stays_local(self):
        cloud = Fake("claude")
        f = make(claude=cloud, local=Fake("local", local=True))
        f.set_mode("private")
        self.assertEqual(f.ask("write an essay about privacy").provider, "local")
        self.assertEqual(cloud.calls, 0)

    def test_forced_provider(self):
        f = make(claude=Fake("claude"), gemini=Fake("gemini"))
        f.set_mode("gemini")
        self.assertEqual(f.ask("debug this function").provider, "gemini")

    def test_council_merges(self):
        f = make(claude=Fake("claude", answer="merged"), gemini=Fake("gemini"),
                 local=Fake("local", local=True))
        f.set_mode("council")
        r = f.ask("what is the best way to learn math")
        self.assertTrue(r.provider.startswith("council("))
        self.assertEqual(r.text, "merged")

    def test_history_kept(self):
        f = make(claude=Fake("claude"))
        f.ask("write a poem")
        self.assertEqual(len(f.history), 2)
        f.reset()
        self.assertEqual(f.history, [])

    def test_nothing_available(self):
        f = make(claude=Fake("claude", up=False))
        with self.assertRaises(ProviderError):
            f.ask("hi")

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            make(claude=Fake("claude")).set_mode("nope")


if __name__ == "__main__":
    unittest.main()
