# RouteNote — Incident IQ Escalation Note Automation

A lightweight Windows desktop text-expander built in Python for Polk County Public Schools Network Managers. Type a queue trigger anywhere in the comment box (such as inside Incident IQ), enter or scan the device's **Asset ID** and **Serial Number** in the pop-up prompt, and RouteNote automatically pastes a standardized escalation note into your ticket.

## Quick Start (No Python Required)

1. **Download `routenote.exe`:**
   * Go to the [**Releases**](https://github.com/NatSmathers/RouteNote-Incident-IQ-Escalation-Note-Automation/releases/latest) page on the right sidebar and download **`routenote.exe`** under **Assets**.
2. **Launch RouteNote:**
   * Double-click **`routenote.exe`**. *(If Windows SmartScreen appears, click **More info** → **Run anyway**.)*
   * RouteNote runs silently in the background with no command prompt window and prevents duplicate instances if clicked more than once.
3. **Run Automatically at Login (Recommended):**
   * Press `Win + R`, type `shell:startup`, and press **Enter**.
   * Place **`routenote.exe`** (or a shortcut to it) inside the Startup folder so it launches automatically every time you sign in.

## Customizing Triggers & Templates

On first launch, RouteNote automatically creates a configuration folder in your user profile:

```text
C:\Users\<YourUsername>\RouteNote\templates.json
