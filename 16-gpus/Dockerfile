# Ollama with the model baked in, so a fresh GPU instance never waits for a download
FROM ollama/ollama:0.40.16
ENV OLLAMA_HOST=0.0.0.0:8080 OLLAMA_MODELS=/models OLLAMA_KEEP_ALIVE=-1
RUN ollama serve & sleep 5 && ollama pull gemma3:1b
ENTRYPOINT ["ollama", "serve"]
