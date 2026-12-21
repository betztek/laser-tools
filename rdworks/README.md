# RDWorks presets

RDWorks V8 keeps saved layer settings in its **Parameter Library** (layer
parameters dialog → Parameter Library: save the current layer's settings
under a name, or load a saved set; RDWorks V8.01.19 user manual §4.10.2).

## Where the file is

Not confirmed on this machine. What is known:

- The library is a file in the RDWorks install folder, not in your user
  profile. The LaserUser/RDWorksLab forum has a thread on it titled
  "Parameter Library and Param.lib files" (assumed name: `Param.lib`; the
  thread could not be read from here).
- Default install folders: `C:\RDWorksV8\` or
  `C:\Program Files (x86)\RDWorksV8\` (assumed, varies by installer).

To find it for certain:

1. In RDWorks, open any layer's parameters, open the Parameter Library, and
   save a throwaway entry.
2. In File Explorer, open the RDWorks install folder (right-click the RDWorks
   shortcut → Open file location), sort by **Date modified**, newest first.
3. The file that just changed is the library. Send it (zip it if the chat
   won't take the extension), plus the full folder path.

## What gets committed

`rdworks/` holds the library file once it has been checked for anything
that should not be public (machine serials, names, vendor-supplied files
that are not ours to share). The settings themselves are also copied, in
readable form, into the material files in `materials/`, because the library
format is binary or undocumented (assumed until the file is seen).

Treat the library in git as a backup and history, not the source of truth:
RDWorks only reads its own copy.
