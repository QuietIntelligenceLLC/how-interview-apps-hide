# How "undetectable" interview apps hide on a Mac

AI interview assistants promise that nobody sees them when you share your screen. This repo has a small script that reads how a Mac app
does that, the public download links of 15 such products, and what the script found on December 24, 2026.

**The result in one sentence:** all 15 hide with the same macOS setting (`NSWindow.sharingType = none`), and we found no second protection in any
of them. An Apple engineer wrote about that setting: ["At this time there are no public APIs for preventing screen
capture."](https://developer.apple.com/forums/thread/792152)

Where the setting works and where it fails (by macOS version, in Zoom, Chrome and Safari), and what each company says on its own help pages, is in the
article: **[Undetectable AI interview assistants: we read 18 apps](https://interviewwhisperer.app/undetectable-ai-interview-assistants?utm_source=github&utm_medium=readme&utm_campaign=hiding18)**.
The other three of the 18 have public code (Natively, Cheating Daddy, Pluely).

| Product | Version | Built with | What sets it | Name of the program on your Mac |
|---|---|---|---|---|
| Cluely | 2.1.47 | Electron 40.8.0 | `setContentProtection` | Cluely (New) |
| Parakeet AI | 3.10.130 | Electron 45.2.2 | `setContentProtection` | ParakeetAI |
| Interview Coder | 3.0.1 | Electron 38.0.0 | `setContentProtection` | systemcontainer |
| LockedIn AI | 2.0.6 | Electron 44.3.0 | `setContentProtection` | LockedIn |
| Final Round AI | 3.0.16 | Electron 39.2.7 | `setContentProtection` | Final Round |
| Verve AI | 2.3.18 | Electron 43.7.9 | `setContentProtection` | Verve AI |
| Interview Hammer | 3.4.6 | Flutter | `setSharingType` | InterviewHammer |
| Leetcode Wizard | 2.7.1 | Electron 34.5.8 | `setContentProtection` | Leetcode Wizard |
| InterviewMan | 2.7.26 | Flutter | `setSharingType` | audioanalyticsd |
| MeetAssist | 2.7.0 | Electron 42.4.0 | `setContentProtection` | MeetAssist |
| AceRound | 0.3.25 | Tauri | `contentProtected`, `set_content_protected`, `setSharingType`, `sharingType` | AceRound |
| Linkjob AI | 0.6.9 | Tauri | `contentProtected`, `set_content_protected`, `setSharingType` | Lynccontainer |
| hCalls | 0.1.0 | Tauri | `contentProtected`, `set_content_protected`, `setSharingType` | hcalls |
| Interview Sidekick | 0.3.19 | Electron 39.2.6 | `setContentProtection`, `NSWindowSharingNone` | SystemAgent |
| Beyz AI | 0.1.10 | Electron 41.2.0 | `setContentProtection` | Beyz |
| Beyz AI Screen Solver | 0.0.8 | Electron 41.2.0 | `setContentProtection` | Beyz Screen Solver |

"Name of the program" is what the file is called inside the download. `audioanalyticsd` is also the name of a service of macOS itself.

## Repeat it

You need a Mac and Python 3.10 or newer, nothing else.

    python3 read_apps.py apps.json my_result.json
    python3 read_apps.py apps.json my_result.json "Cluely"

The script downloads one file at a time (about 2.7 GB for the whole list), opens it read-only, searches every file inside for the names under which an app
can switch the setting on, and deletes the download. It never starts an app and never signs in anywhere. Some links have a version number in them,
so replace a link that is gone with the current one from the maker's page.

## What this can't tell you

- A name in a file shows what an app can use. It doesn't prove what the app does in every case.
- This script looks only for the setting. We also searched the same files for the other ways that we know, and found none. That list isn't in the script,
  because our own app uses one of them on older versions of macOS.
- An update can change it tomorrow. The versions are in the table.
- We tested the setting with a window of our own, not each app.

## Who made this

Quiet Intelligence LLC. We make [InterviewWhisperer](https://interviewwhisperer.app/?utm_source=github&utm_medium=readme&utm_campaign=hiding18), an app that
competes with the ones above and that uses the same setting. If a row is wrong, open an issue or write to support@interviewwhisperer.app, and we'll correct it.

The script is under the MIT license. The result is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): use it, and link to this repo or to the article.
