"""Human approval policy for actions with external side effects."""

# Read operations are intentionally absent. Sending messages or changing
# external resources must be explicitly approved by the user.
SENSITIVE_ACTIONS = {
    "telegram.send",
    "github.write",
    "calendar.write",
    "drive.write",
    "gmail.send",
    "youtube.publish",
    "instagram.publish",
}


def requires_approval(action: str) -> bool:
    return action in SENSITIVE_ACTIONS


def approve(action: str, approved: bool) -> bool:
    """Return whether an action is allowed to proceed."""
    if requires_approval(action):
        return approved
    return True
