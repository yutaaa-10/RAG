import json

data = {"sear": [{"question_id": "q1", "question": "How to configure OpenAI server?", "retrieved_sources": [{"file_path": "data/raw/vllm-0.10.1/docs/serving/openai_compatible_server.md", "first_character_index": 9867, "last_character_index": 10100},{"file_path": "data/raw/vllm-0.10.1/vllm/entrypoints/openai/api_server.py", "first_character_index": 267, "last_character_index": 400}]}], "k":10}
wata = {
	"search_results": [
		{"question_id": "q1",
			"question": "How to configure OpenAI server?",
			"retrieved_sources": [
				{"file_path": "data/raw/vllm-0.10.1/docs/serving/openai_compatible_server.md",
				"first_character_index": 9867,
				"last_character_index": 10100
				},
				{"file_path": "data/raw/vllm-0.10.1/vllm/entrypoints/openai/api_server.py",
				"first_character_index": 267,
				"last_character_index": 400
				}
				]
				}
				],
				"k":10
				}
text = json.dumps(wata, ensure_ascii=False, indent=1)
print(text)

