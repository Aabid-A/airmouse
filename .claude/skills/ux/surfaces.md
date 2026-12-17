# Non-web surfaces

**Desktop and native.** Follow the platform's menu names, shortcuts, back behaviour
and window conventions. Put frequent actions within keyboard reach and show their
shortcuts in menus. Opening a dialog moves focus into it. Closing it restores focus
to the caller. Check resizing, text scaling and switching windows with unsaved work.

**Terminal interfaces.** Give a TUI a visible current mode, a reachable help screen
and a way back from each panel. Retain selection when refreshing a long list.
Verify that status and selection remain legible without colour and at a narrow width.

**Command lines.** Make the common command discoverable in help with one runnable
example. Keep machine-readable results on stdout and diagnostics and progress on
stderr. Define exit codes for success, invalid input and runtime failure. Check
piped output, disabled colour, interrupted operations and a noninteractive shell.

**Voice.** Tell the person when listening starts and stops. Offer a short correction
or cancellation path for a misheard command. Confirm consequential actions before
performing them. Specify the fallback for silence, noisy input or unavailable audio.

**Hardware and real-time input.** Describe disconnected, calibrating, ready, active
and signal-lost states. Name the signal that distinguishes them and the feedback a
person receives. Set a task-specific latency budget measured from input to feedback.
During calibration, show progress and how to retry. Provide an exit independent
of the sensor being calibrated and test it while input is missing.
