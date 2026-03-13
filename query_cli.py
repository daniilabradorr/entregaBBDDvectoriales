from __future__ import annotations

import argparse

from rag_pipeline import generate_answer


def main() -> None:
    parser = argparse.ArgumentParser(description='Consulta el sistema RAG desde terminal.')
    parser.add_argument('question', type=str, help='Pregunta en lenguaje natural')
    args = parser.parse_args()

    result = generate_answer(args.question)
    print('\nRESPUESTA\n')
    print(result['answer'])
    if result.get('sources'):
        print('\nFUENTES\n')
        for idx, src in enumerate(result['sources'], start=1):
            print(f"[{idx}] {src['title']} - {src['url']}")


if __name__ == '__main__':
    main()
