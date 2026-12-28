# W18: for the second computer

This folder sends Windows to the waiting MacBook over a USB-C cable. It installs nothing here and nothing on the MacBook.
Use a Mac or Linux computer that you trust. Keep the whole folder together.

## Part B: check the files (the MacBook is not connected)

Open the Terminal app, go into this folder, and run:

    python3 w18.py check

It must say **ALL FILES ARE RIGHT**. On a Mac without Apple's command line tools, macOS offers to install them the first time. Say yes, wait, and run the line again.

## Part C: send Windows (only after the backup, and only when we have agreed on it)

1. On the MacBook: start `WinStart` and wait for `Running proxy...`
2. Connect the cable to the MacBook's **left-front** USB-C port.
3. Here, run:

       python3 w18.py start

4. It checks the files again, looks for the MacBook, and asks you to type `START`.
5. Film the MacBook's screen. Don't press anything in Windows.
6. **To stop:** hold the MacBook's power button for about 10 seconds.
7. Copy the folder `results` back to the MacBook. It is the recording.

On Linux, `Permission denied` for the port means: run the same line with `sudo` in front.

## Not for sharing

The folder contains a part of Microsoft's Windows. It is only for this MacBook. Delete the folder here when W18 is done.
