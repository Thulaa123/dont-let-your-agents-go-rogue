#!/usr/bin/env python3
"""Uncomment one task block in the lab's main.tf and fill its FILL_ME_IN values.

Usage (run inside ~/agent-security-lab/terraform):
    python3 ~/fill_task.py 3
    python3 ~/fill_task.py 4

The lab's main.tf keeps the Task 3 and Task 4 resources inside /* ... */ comment
blocks that start with a line like "# Task 3: ...". This script:
  1. finds that block,
  2. replaces each "FILL_ME_IN" with the value the task needs,
  3. removes the /* and */ lines around that block only,
  4. prints every line it changed so you can check it.

Nothing else in the file is touched. A backup of the original file should be at
~/main.tf.orig (made in Task 1). To start over:
    cp ~/main.tf.orig ~/agent-security-lab/terraform/main.tf
"""
import re
import sys

GATEWAY_ID = "google_network_services_agent_gateway.agent-egress-gateway.id"


def extension_id(text):
    """Resource ID of the Model Armor authz extension defined in main.tf."""
    match = re.search(
        r'resource\s+"google_network_services_authz_extension"\s+"([^"]*model-armor[^"]*)"',
        text,
    )
    name = match.group(1) if match else "model-armor-extension"
    return "google_network_services_authz_extension.%s.id" % name


def value_for(line, previous_line, current_resource, ext_id):
    """Pick the value that replaces FILL_ME_IN on this line."""
    if "filter_enforcement" in line:
        return '"ENABLED"'  # turn the prompt injection / jailbreak filter on
    if "role" in line:
        if "model-armor" in current_resource:
            return '"roles/modelarmor.user"'  # gateway may call Model Armor
        return '"roles/aiplatform.user"'  # agent may call Agent Platform
    if "extension" in previous_line:
        return ext_id  # who decides: the Model Armor extension
    return GATEWAY_ID  # which gateway the policy guards


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("3", "4"):
        sys.exit("Usage: python3 fill_task.py 3   (or 4)")
    task = sys.argv[1]
    path = "main.tf"

    with open(path) as f:
        text = f.read()
    lines = text.split("\n")

    try:
        start = next(i for i, l in enumerate(lines) if l.startswith("# Task %s:" % task))
    except StopIteration:
        sys.exit("Could not find '# Task %s:' in main.tf. Are you in the terraform folder?" % task)

    if start == 0 or lines[start - 1].strip() != "/*":
        sys.exit("Task %s is already uncommented. Nothing changed." % task)

    end = next(i for i in range(start, len(lines)) if lines[i].strip() == "*/")
    ext_id = extension_id(text)

    current_resource = ""
    changed = 0
    for i in range(start, end):
        if lines[i].startswith("resource "):
            current_resource = lines[i]
        if "FILL_ME_IN" not in lines[i]:
            continue
        new_value = value_for(lines[i], lines[i - 1], current_resource, ext_id)
        lines[i] = lines[i].replace('"FILL_ME_IN"', new_value)
        changed += 1
        print("line %d -> %s" % (i + 1, lines[i].strip()))

    # Remove the closing */ first so the opening line number stays valid.
    del lines[end]
    del lines[start - 1]

    with open(path, "w") as f:
        f.write("\n".join(lines))
    print("Task %s block uncommented, %d value(s) filled." % (task, changed))


if __name__ == "__main__":
    main()
