from email_assistant.gmail import (
    get_gmail_service,
    list_emails,
    get_email
)


def main():

    service = get_gmail_service()

    print("Gmail authentication successful!")

    messages = list_emails(
        service,
        max_results=5
    )

    print(f"Found {len(messages)} emails")

    for message in messages:

        email = get_email(
            service,
            message["id"]
        )

        print("\n--------------------")
        print("From:", email["author"])
        print("To:", email["to"])
        print("Subject:", email["subject"])
        print("Content:", email["email_thread"][:200])


if __name__ == "__main__":
    main()