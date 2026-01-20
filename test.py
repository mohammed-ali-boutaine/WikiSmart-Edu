import os
from groq import Groq
from dotenv import load_dotenv

# Load API key
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Please set GROQ_API_KEY in your .env file")

# Initialize client
client = Groq(api_key=api_key)

# Text to summarize
text_to_summarize = """
Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of performing tasks 
that usually require human intelligence. These include understanding natural language, recognizing patterns, making decisions, 
and solving problems. AI systems can range from rule-based algorithms to advanced machine learning models that improve 
over time with data.
"""

# Create a prompt
prompt = f"Summarize this text in 2 sentences:\n\n{text_to_summarize}"

# Call Groq LLM
completion = client.chat.completions.create(
    model="meta-llama/llama-4-scout-17b-16e-instruct",
    messages=[
        {"role": "system", "content": "You are a helpful assistant that summarizes text."},
        {"role": "user", "content": prompt}
    ],
    temperature=0.3,
    max_tokens=100,
    # temperature=1,
    # max_completion_tokens=1024,
    # top_p=1,
    # stream=True,
    # stop=None
)

# Print result
summary = completion.choices[0].message.content
print("=== Summary ===")
print(summary)
