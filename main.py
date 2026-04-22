import argparse
import sys

from providers import GenerationError, generate_content


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate structured academic research paper content from a topic."
    )
    parser.add_argument("topic", nargs="*", help="Research topic")
    parser.add_argument(
        "--provider",
        default="offline",
        choices=["offline", "openai"],
        help="Generation backend to use.",
    )
    parser.add_argument(
        "--model",
        default="",
        help="OpenAI model name. Used only when --provider openai is selected.",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args(sys.argv[1:])
    topic = " ".join(args.topic).strip()

    if not topic:
        topic = input("Enter research topic: ").strip()

    if not topic:
        raise SystemExit("A research topic is required.")

    try:
        print(generate_content(topic, provider_name=args.provider, model=args.model or None))
    except GenerationError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
