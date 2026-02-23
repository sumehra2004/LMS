import argparse
import sys
from report_service import ReportService


def main():
    parser = argparse.ArgumentParser(description="Batch Report Generator")
    parser.add_argument("--input", required=True, help="Input folder path")
    parser.add_argument("--output", required=True, help="Output folder path")

    args = parser.parse_args()

    try:
        service = ReportService(args.input, args.output)
        service.run()
        print("Report generated successfully.")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
