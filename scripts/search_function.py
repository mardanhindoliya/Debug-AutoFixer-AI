from utils.embedding import search_codebase


def main():
    print("AutoFixer semantic function search")
    while True:
        query = input("\nDescribe the bug (or type 'exit'): \n> ").strip()
        if query.lower() in {"exit", "quit"}:
            break
        if not query:
            continue
        matches, _ = search_codebase(query, top_k=3)
        if not matches:
            print("No matching functions found.")
            continue
        for rank, match in enumerate(matches, 1):
            print(f"\n{rank}. {match['name']} - {match['file_path']}:{match.get('start_line', '?')}")
            print(f"Similarity: {match['score']:.3f}")
            print(match['code'])


if __name__ == "__main__":
    main()
