# Never Ending Crypto - TUCTF26

Write-up và solver cho challenge `Never Ending Crypto`.

## Cấu trúc

```text
common.py              # Morse, un_l2 và TCP client
one_file_solver.py     # Solver độc lập cho cả 8 level
solve_all.py           # Solver dùng các module trong levels/
solve_level.py         # Chạy một level riêng
levels/level0.py       # Morse thuần
levels/level1.py       # ROT13 + Morse
levels/level2.py       # Hoán vị 3 nhóm + Morse
levels/level3.py       # Bảng thay thế TAILOR + Morse
levels/level4.py       # Hoán vị 3 nhóm + ROT13 + Morse
levels/level5.py       # Vigenère với khóa SKYBOAT + Morse
levels/level6.py       # Bảng WORLD + hoán vị 3 nhóm + Morse
levels/level7.py       # Bảng token Morse tuần hoàn 8 vị trí
```

## Chạy solver một file

```powershell
python one_file_solver.py
```

File này không phụ thuộc vào `common.py` hoặc thư mục `levels/`.

## Chạy từng level

```powershell
python solve_level.py 0
python solve_level.py 1
```

Thay số cuối bằng level từ `0` đến `7`.

## Ý tưởng giải

Mỗi level có một chosen-plaintext oracle. Gửi chuỗi đã biết, giải lớp Morse, so sánh plaintext/ciphertext, rồi dựng decoder đảo ngược. Các phép biến đổi phải được đảo theo thứ tự ngược với lúc mã hóa.

| Level | Phép mã hóa | Phép giải |
|---|---|---|
| 0 | Morse | Giải Morse |
| 1 | ROT13 rồi Morse | Giải Morse rồi ROT13 |
| 2 | Hoán vị `s[0::3] + s[1::3] + s[2::3]` rồi Morse | `un_l2` rồi giải Morse |
| 3 | Thay thế bảng keyword `TAILOR` rồi Morse | Giải Morse rồi dùng bảng ngược |
| 4 | Hoán vị 3 nhóm, ROT13, Morse | Giải Morse, `un_l2`, ROT13 |
| 5 | Vigenère khóa `SKYBOAT`, Morse | Giải Morse rồi trừ keystream |
| 6 | Thay thế bảng `WORLD`, hoán vị 3 nhóm, Morse | Giải Morse, `un_l2`, bảng ngược |
| 7 | Thay thế token theo chu kỳ 8 và hoán vị token | `un_l2` trên list token, tra bảng theo `i % 8` |

## Flag

```text
TUCTF{w0w_wh4t_4_g4m3_0f_n3c}
```
