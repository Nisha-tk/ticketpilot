# Local embedding library
from fastembed import TextEmbedding

# Small English model that produces 384 numbers per text
MODEL_NAME = "BAAI/bge-small-en-v1.5"

# Load the model (downloads it on the first run)
model = TextEmbedding(model_name=MODEL_NAME)

# Sample ticket texts: two similar, one different
texts = ["VPN not connecting", "Cannot access the office network remotely", "Printer is out of ink"]

# Convert each text into a vector
vectors = list(model.embed(texts))

# Show the vector size
print(len(vectors[0]))

# Compare the first text with the others (higher means closer in meaning)
for text, vector in zip(texts[1:], vectors[1:]):
    score = vectors[0] @ vector / ((vectors[0] @ vectors[0]) ** 0.5 * (vector @ vector) ** 0.5)
    print(text, round(float(score), 3))