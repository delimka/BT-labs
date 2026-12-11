# Case study: two days, one starter app, a lot of things going wrong

This is what actually happened when I let the agents build the first real piece of BT Labs. I'm writing it
down because the interesting part isn't that agents can write code. It's what it takes to trust the code.

## The task

Before any app idea gets approved, I wanted one template every future app would start from, so the risky
native stuff only has to be solved once: local data, ads with consent, in-app purchase, a signed release
build. On Windows, without paid build services.

The task file had twelve acceptance criteria. Things like "UMP consent is requested before any ad loads"
and "release AAB builds locally, signed with a key that is never committed". The developer agent got the
task, the QA agent would check it, and I'd only look at the result.

## Day 1: the build that wouldn't build

The developer scaffolded an Expo SDK 58 app, wrote the SQLite migrations, the consent-gated ads and the Pro
purchase, 40 tests, all green. Then the first Android build ran for 47 minutes and failed with
`ninja: error: manifest 'build.ninja' still dirty after 100 tries`.

It took a while to figure out. pnpm's default layout nests packages so deep that some C++ build paths hit
271 characters, over the Windows 260 limit, and the ninja bundled with CMake 3.22 just can't see those
files. Turning on Windows long paths didn't help. The fix was two things together: pnpm's hoisted layout
and CMake 3.31.6. Both are now in the lessons file and in the mobile skill, so no agent has to find this
again.

Then at 21:50 Claude hit its 5-hour limit in the middle of the task.

## The handoff

This is the part I'm most happy about. The developer had been writing its progress into the task file as it
went. When it stopped, I opened Codex, told it to continue, and it picked up from the file: found a pnpm
process still hanging, killed it, re-ran the install and checks, finished the build, and verified the app on
an emulator. Consent form first, then a real `Test Ad` banner, a note that survived killing the app, and the
purchase buttons failing politely because the emulator has no Play Store.

That night I asked for the handoff to happen by itself next time. That became
[BT-agent-runtime](https://github.com/delimka/BT-agent-runtime).

## Day 2: QA says no

The developer marked the task done. QA re-ran everything (all green) and still failed it.

The problem: if a user picks a delayed payment method, Play reports the purchase as "pending". The code
showed a message and returned, but never cleared the busy flag. So "Get Pro" would spin forever and "Restore
purchases" stayed disabled until the app was restarted. No test caught it because nobody had tested the
pending case. Every app built from the template would have shipped with it.

QA also found five smaller things: no timeouts on Play calls, a race where a cached "Pro" value could
overwrite a fresher answer from Play, release builds that would happily ship Google's sample ad IDs, wrong
error messages on devices without Play, and a double-tap that saved a note twice.

The developer moved the purchase logic into a plain TypeScript controller with no React in it, so every
outcome could be tested against a fake store. Tests went from 40 to 82. To make sure the new tests weren't
decorative, it put each bug back on purpose and checked that exactly the right test failed.

QA's second pass found three more small issues (a few Gradle tasks that slip past the release guard, among
them). They're a separate follow-up task now, to be fixed before the first real app ships.

The same thing happened to the handoff runner, by the way. Its first version had a list of statuses that
mean "stop". QA noticed that any status not on that list, say a custom "parked", would get overwritten on a
quota error and the task handed to the other agent, right past my approval. Now it's an allowlist of
statuses that mean "go", with a test for exactly that.

## Things that went wrong on my side of the fence

- I asked to hide the roles and skills from the public repo. The agent untracked them correctly, then
  switched branches to merge, and git deleted the now-ignored files from disk. It restored them from
  history and found three lost lines in an earlier agent's transcript. That's a lesson in the file now too.
- Four agents in parallel burned the whole 5-hour limit in about three hours. Every role was quietly running
  on the most expensive model. Now each role has its own model and effort level, there are at most two
  parallel agents, and QA re-reviews only look at what changed (but still run the full test suite).

## What I'd tell someone trying this

- The task file matters more than the prompt. Acceptance criteria and a handoff section that the agent
  keeps current is what made the Codex takeover possible.
- Don't let the agent that wrote the code be the one that says it's done.
- "Tests pass" means nothing until you've seen a test fail for the right reason.
- Write every lesson down where the next agent will read it. The same mistake twice is on you, not the
  model.

## Where things are

- The template: [bt-expo-starter](https://github.com/delimka/bt-expo-starter). Its git history is the
  agents' actual commits.
- The handoff runner: [BT-agent-runtime](https://github.com/delimka/BT-agent-runtime).
- The rules, roles and skills that ran all this: this repo.

No app in the store yet. That's next.
