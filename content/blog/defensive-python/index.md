# Defensive Python: Trust the Input Less

Defensive code makes three separate decisions: which values to accept, how to serialize those values, and where a link may lead. Make each decision at its own boundary.

## Validate what the application expects

This fictional settings reader accepts an integer retry budget from zero through three. It rejects strings rather than guessing what they mean. It rejects booleans too, because they are not valid budgets in this application.

```
def retry_budget(value):
    if type(value) is not int or not 0 <= value <= 3:
        raise ValueError("Retry budget must be an integer from 0 to 3")
    return value
```

## Escape at the output boundary

Keep the original value as data. Escape it just before insertion into the intended output context. This example inserts a label as HTML text:

```
from html import escape
label = "Desk <guest> & operator"
paragraph = f"<p>{escape(label)}</p>"
```

Quoted HTML attributes also need quote escaping. Neither use decides whether an escaped URL is an approved destination.

## Apply a URL policy

For a fixed navigation menu, the application can accept a known route name and look it up in a map of approved destinations. A Markdown renderer needs a broader policy: this generator checks link and image destinations, and renders rejected destinations as plain text. For example, `mailto:` is allowed for links and rejected for image sources.

### Test both sides of each rule

- Accept the valid retry bounds and reject out-of-range values, strings, and booleans.
- Check that punctuation in a label becomes escaped HTML without changing the displayed text.
- Keep approved links functional. Assert that rejected destinations produce inert text and no link or image attribute.

These controls reduce specific risks. They do not provide comprehensive HTML sanitization, make a linked site trustworthy, or guarantee safety for arbitrary untrusted input. The generator assumes a trusted template. See [About the journal](/about/) for more limits.
