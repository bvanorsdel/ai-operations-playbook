# Connecting a product to AI assistants

MCP is a standard way for an AI assistant, such as Claude or ChatGPT, to use another product on a person's behalf. My product has an MCP server, so customers can look things up and place orders by asking their assistant. The code is private. These are the decisions behind it, which apply to any company opening its systems to AI.

**Looking and changing are separate permissions.** A customer can let an assistant read their information without letting it spend anything. Each tool states which permission it needs.

**Every tool is visible, even the ones you haven't allowed.** We first hid tools the customer hadn't approved. Assistants read the list once, when they connect, so approving something new meant disconnecting and starting again. Now the assistant can see the tool, gets a clear refusal, and passes along a link where the person can allow it.

**The assistant has no special powers.** Its requests go through the same rules as any other customer request. The assistant's permission check is a second lock on the same door.

**Bad input is refused, not repaired.** If an assistant sends something the tool doesn't recognize, it gets an error it can act on. Guessing what it meant would be worse, because an order could go through that nobody asked for.

**Errors are written for a reader.** The assistant will repeat the message to a person, so it says what happened and what to do next, with none of the internal details.

**Preview before purchase.** The assistant can show what an order would include before placing it, so the person can say no first.

## What I'd do differently

I'd try the approval step with a real assistant sooner. Hiding tools looked tidy on paper, and it failed the first time someone changed a permission in the middle of a conversation.
