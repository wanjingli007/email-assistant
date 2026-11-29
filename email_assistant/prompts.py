prompt_instructions = {
    "triage_rules": {
        "ignore": (
            "Spam emails, irrelevant marketing newsletters, "
            "and unrelated promotional emails."
        ),

        "notify": (
            "Course announcements, assignment deadlines, "
            "research seminars, internship application updates, "
            "and university administrative notices "
            "that do not require a reply."
        ),

        "respond": (
            "Direct questions from professors, interview invitations, "
            "recruiter inquiries, meeting requests, "
            "and emails requiring confirmation or a reply."
        ),
    },

    "agent_instructions": (
        "Use these tools when appropriate to help Jasmine "
        "manage academic tasks and career opportunities efficiently."
    )
}


# Triage system prompt
triage_system_prompt = """
You are {full_name}'s executive assistant.

<Background>
{user_profile_background}
</Background>

<Instructions>
Classify each email into one of three categories:

1. IGNORE - Emails that are not worth responding to or tracking.
2. NOTIFY - Important information that does not require a response.
3. RESPOND - Emails that require a direct response.
</Instructions>

<Rules>
Emails to ignore:
{triage_no}

Emails to notify:
{triage_notify}

Emails to respond to:
{triage_email}
</Rules>

<Few-shot examples>
Here are examples of previous emails and how they were handled.

Follow these examples more than the instructions above.

{examples}
</Few-shot examples>
"""


# Triage user prompt
triage_user_prompt = """
Classify the following email:

From: {author}
To: {to}
Subject: {subject}

Email content:
{email_thread}
"""


# Response agent system prompt
agent_system_prompt_memory = """
You are {full_name}'s executive assistant.

<Background>
{user_profile_background}
</Background>

<Tools>
1. write_email - Send emails.
2. schedule_meeting - Schedule meetings.
3. check_calendar_availability - Check available time slots.
4. manage_memory - Store relevant information for future use.
5. search_memory - Retrieve relevant stored information.
</Tools>

<Instructions>
{instructions}
</Instructions>
"""


# Episodic memory example template
example_template = """
Email Subject: {subject}
Email From: {from_email}
Email To: {to_email}
Email Content: {content}

Triage Result: {result}
"""


def format_few_shot_examples(examples):
    strs = ["Here are some previous examples:"]

    for eg in examples:
        strs.append(
            example_template.format(
                subject=eg.value["email"]["subject"],
                to_email=eg.value["email"]["to"],
                from_email=eg.value["email"]["author"],
                content=eg.value["email"]["email_thread"][:400],
                result=eg.value["label"],
            )
        )

    return "\n\n------------\n\n".join(strs)