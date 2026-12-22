# A hook

A hook runs a command on an event, whether or not anyone remembers. Keep it small:

- **Event and what it guards:** <e.g. before a send: no key or token leaves the computer>.
- **Command:** one script in the home, standard library, that exits 0 to let the action through and
  non-zero, with one plain line saying why, to stop it. It reads; it changes nothing.
- **It never blocks on something only to look at:** only on what must be fixed.
- **Approval:** a hook of the home's own runs from the install on, so the go on its draft is the
  approval; an outside package's is approved by the owner, `apm approve <package>`.
- **Test both ways** in a scratch folder: a case it must stop, and a clean one it must let through.
