Blockly's media folder (sprites for the zoom controls and trash can, cursors,
click/delete sounds), copied unchanged from the `blockly` npm package,
version 12.3.1 -- the version of `../blockly_compressed.js` -- under the
Apache License 2.0 (see the repository's LICENSE). Tarball checked against the
registry's sha512 integrity:
sha512-BbWUcpqroY241XgSxTuAiEMHeIZ6u3+oD2zOATf3Fi+0NMWJ/MdMtuSkOcDCSk6Nc7WR3z5n9GHKqz2L+3kQOQ==
The page passes `media: 'lib/media/'` to `Blockly.inject`, so nothing is
loaded from the internet. Update this folder together with Blockly.
