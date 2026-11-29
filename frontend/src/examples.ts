export interface ExamplePrompt {
  label: string;
  hint: string;
  prompt: string;
}

export const EXAMPLE_PROMPTS: readonly ExamplePrompt[] = [
  {
    label: "Verbose",
    hint: "Has filler for the optimizer to remove",
    prompt:
      "Hello! I hope you are doing well. I was just wondering if you could please be so kind as to " +
      "help me out with something. Basically, I would really like you to explain to me, if at all " +
      "possible, what the main differences are between a list and a tuple in Python. Please " +
      "explain the differences between a list and a tuple in Python. Thank you so much in advance!",
  },
  {
    label: "Simple",
    hint: "A short factual question",
    prompt: "What is photosynthesis?",
  },
  {
    label: "Multi-step reasoning",
    hint: "Needs several steps to solve",
    prompt:
      "A train leaves station A at 9:00 travelling at 60 km/h towards station B, which is 300 km " +
      "away. A second train leaves station B at 10:00 travelling at 90 km/h towards station A. At " +
      "what time do they meet, and how far from station A? Explain each step.",
  },
  {
    label: "Paraphrase of Simple",
    hint: "Run Simple first, then this, to test the cache",
    prompt: "Can you explain what photosynthesis is?",
  },
];
