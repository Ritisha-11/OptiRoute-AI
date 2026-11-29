export interface ExamplePrompt {
  label: string;
  hint: string;
  prompt: string;
}

export const EXAMPLE_PROMPTS: readonly ExamplePrompt[] = [
  {
    label: "1. Simple question",
    hint: "Gets a new answer and saves it if no problem is found",
    prompt: "What is photosynthesis?",
  },
  {
    label: "2. Same question, reworded",
    hint: "Ask this after 1 to see the cache work",
    prompt: "Can you explain what photosynthesis is?",
  },
  {
    label: "3. Wordy question",
    hint: "Shows the prompt optimizer",
    prompt:
      "Hello! I hope you are doing well. I was just wondering if you could please be so kind as to " +
      "help me out with something. Basically, I would really like you to explain to me, if at all " +
      "possible, what the main differences are between a list and a tuple in Python. Please " +
      "explain the differences between a list and a tuple in Python. Thank you so much in advance!",
  },
  {
    label: "4. Reasoning problem",
    hint: "Slower: the answer may be cut off",
    prompt:
      "A train leaves station A at 9:00 travelling at 60 km/h towards station B, which is 300 km " +
      "away. A second train leaves station B at 10:00 travelling at 90 km/h towards station A. At " +
      "what time do they meet, and how far from station A? Explain each step.",
  },
];
