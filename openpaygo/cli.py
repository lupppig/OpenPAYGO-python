import argparse
import sys

from openpaygo.token_decode import OpenPAYGOTokenDecoder
from openpaygo.token_encode import OpenPAYGOTokenEncoder
from openpaygo.token_shared import TokenType


def token_generate(args: argparse.Namespace) -> None:
    try:
        if args.type == "ADD_TIME":
            token_type = TokenType.ADD_TIME
        elif args.type == "SET_TIME":
            token_type = TokenType.SET_TIME
        elif args.type == "DISABLE_PAYG":
            token_type = TokenType.DISABLE_PAYG
        elif args.type == "COUNTER_SYNC":
            token_type = TokenType.COUNTER_SYNC
        else:
            print(f"Error: Unknown token type {args.type}")
            sys.exit(1)

        new_count, token = OpenPAYGOTokenEncoder.generate_token(
            secret_key=args.key,
            count=args.count,
            value=args.value,
            token_type=token_type,
            value_divider=args.value_divider,
            restricted_digit_set=args.restricted_digit_set,
            extended_token=args.extended_token,
        )
        print("Successfully generated token!")
        print(f"Token: {token}")
        print(f"New Count: {new_count}")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


def token_decode(args: argparse.Namespace) -> None:
    try:
        value, token_type, updated_count, updated_used_counts = (
            OpenPAYGOTokenDecoder.decode_token(
                token=args.token,
                secret_key=args.key,
                count=args.count,
                value_divider=args.value_divider,
                restricted_digit_set=args.restricted_digit_set,
            )
        )

        type_str = "INVALID"
        if token_type == TokenType.ADD_TIME:
            type_str = "ADD_TIME"
        elif token_type == TokenType.SET_TIME:
            type_str = "SET_TIME"
        elif token_type == TokenType.DISABLE_PAYG:
            type_str = "DISABLE_PAYG"
        elif token_type == TokenType.COUNTER_SYNC:
            type_str = "COUNTER_SYNC"
        elif token_type == TokenType.ALREADY_USED:
            type_str = "ALREADY_USED"

        is_valid = token_type not in (TokenType.INVALID, TokenType.ALREADY_USED)
        print(f"Valid: {'Yes' if is_valid else 'No'}")
        print(f"Token Type: {type_str}")
        print(f"Value: {value}")
        print(f"Updated Count: {updated_count}")
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="OpenPAYGO CLI: Generate and decode tokens for PAYG hardware."
    )
    subparsers = parser.add_subparsers(
        dest="command", required=True, help="Available commands"
    )

    # Token commands
    token_parser = subparsers.add_parser("token", help="Manage OpenPAYGO tokens")
    token_subparsers = token_parser.add_subparsers(
        dest="token_command", required=True, help="Token operations"
    )

    # generate token
    generate_parser = token_subparsers.add_parser(
        "generate", help="Generate a new OpenPAYGO token"
    )
    generate_parser.add_argument(
        "--key", required=True, help="32-character hexadecimal secret key"
    )
    generate_parser.add_argument(
        "--count", type=int, required=True, help="Current token count"
    )
    generate_parser.add_argument(
        "--value", type=int, help="Value for the token (e.g. days of activation)"
    )
    generate_parser.add_argument(
        "--type",
        default="ADD_TIME",
        choices=["ADD_TIME", "SET_TIME", "DISABLE_PAYG", "COUNTER_SYNC"],
        help="Type of token",
    )
    generate_parser.add_argument(
        "--value-divider", type=int, default=1, help="Value divider"
    )
    generate_parser.add_argument(
        "--restricted-digit-set", action="store_true", help="Format for 1-4 keypad"
    )
    generate_parser.add_argument(
        "--extended-token", action="store_true", help="Generate extended length token"
    )
    generate_parser.set_defaults(func=token_generate)

    # decode token
    decode_parser = token_subparsers.add_parser(
        "decode", help="Decode an OpenPAYGO token"
    )
    decode_parser.add_argument("--token", required=True, help="Token code to decode")
    decode_parser.add_argument(
        "--key", required=True, help="32-character hexadecimal secret key"
    )
    decode_parser.add_argument(
        "--count", type=int, required=True, help="Last valid token count"
    )
    decode_parser.add_argument(
        "--value-divider", type=int, default=1, help="Value divider"
    )
    decode_parser.add_argument(
        "--restricted-digit-set",
        action="store_true",
        help="Parse 1-4 keypad format token",
    )
    decode_parser.set_defaults(func=token_decode)

    args = parser.parse_args()

    # Execute the selected subcommand
    if hasattr(args, "func"):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
