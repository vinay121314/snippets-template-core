# Snippets Template Core

A small Python sample from **Snippets**, a Windows text expander. The desktop app turns a short trigger into a reusable block of text. This repository isolates the text-processing rules so you can run and test them without a GUI, keyboard hook, clipboard, or account.

## What the sample shows

- **Prompt fields:** turn `{{Name}}` and `{{Status|Open,Blocked,Done}}` into ordered field definitions. Repeated fields only need one response; missing values stay visible.
- **Trigger validation:** spot when two templates claim the same exact trigger.
- **Cursor-marker formatting:** preserve inline formatting when a snippet is split at its intended cursor position.
- **Undo matching:** check whether the visible text is consistent with what expanded, allowing a small number of missing characters. The sample does not change any document.

## Try it

With Python 3 on your system, run this from the repository directory:

```sh
python -c "from snip_core import extract_field_specs, apply_fields; t='Hi {{Name}}, ticket status: {{Status|Open,Blocked,Done}}.'; print(extract_field_specs(t)); print(apply_fields(t, {'Name':'Sam','Status':'Done'}))"
python -m unittest -v
```

Expected rendered text: `Hi Sam, ticket status: Done.` All examples are fictional.

## Scope

This is a code sample, not the desktop installer or the full Snippets app. It omits the tray UI, clipboard and keyboard integration, updates, feedback, HTML generation, and persisted user data. It has no third-party dependencies or network calls.

The extracted source retains the original MIT license.
