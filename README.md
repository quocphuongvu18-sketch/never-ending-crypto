# Never Ending Crypto - TUCTF26

Write-up and solver for the Never Ending Crypto challenge.

## Files

```text
one_file_solver.py      # Standalone solver for all 8 levels
NeverEndingCrypto.pdf   # Full write-up
README.md               # This overview
```

GitHub may not preview every page of this PDF in the browser. Use the direct
[PDF download](https://raw.githubusercontent.com/quocphuongvu18-sketch/never-ending-crypto/main/NeverEndingCrypto.pdf)
to download and open the complete 26-page write-up in a PDF reader.

## Run the solver

```powershell
python one_file_solver.py
```

The solver contains the Morse table, socket client, oracle probes, and
decoders for levels 0 through 7 in one file. It does not depend on any other
Python file in this repository.

## Level summary

| Level | Encryption | Inverse |
|---|---|---|
| 0 | Morse | Decode Morse |
| 1 | ROT13, then Morse | Decode Morse, then ROT13 |
| 2 | Three-group transposition, then Morse | `un_l2`, then decode Morse |
| 3 | TAILOR keyword substitution, then Morse | Decode Morse and inverse table |
| 4 | Three-group transposition, ROT13, Morse | Decode Morse, `un_l2`, ROT13 |
| 5 | Vigenere with key `SKYBOAT`, then Morse | Decode Morse and subtract keystream |
| 6 | WORLD keyword substitution, transposition, Morse | Decode Morse, `un_l2`, inverse table |
| 7 | Position-periodic Morse token table and transposition | `un_l2` on tokens, then lookup by `i % 8` |

## Flag

```text
TUCTF{w0w_wh4t_4_g4m3_0f_n3c}
```
