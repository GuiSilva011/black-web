
import struct
from pathlib import Path

ELF = Path("games/black/disc/SLUS_213.76")

TEXT_OFFSET = 0x001000
TEXT_ADDRESS = 0x00100000
TEXT_SIZE = 0x296F48

TARGETS = {
    "FMVPlayer": 0x003F2698,
    "BlackIntroSequence": 0x003F26A8,
    "SkipIntroCredits": 0x003F2700,
    "StartMainMenuSkip": 0x003F2718,
    "StartVideo": 0x003F2730,
    "FmvHasFinished": 0x003F2850,
    "TriggerFMVDone": 0x003FC0C8,
}

data = ELF.read_bytes()
text = data[TEXT_OFFSET:TEXT_OFFSET + TEXT_SIZE]

words = [
    word[0] for word in struct.iter_unpack("<I", text)
]

for name, target in TARGETS.items():
    print(f"\n=== {name} (0x{target:08X}) ===")

    count = 0

    for i, word in enumerate(words):
        opcode = word >> 26

        # LUI
        if opcode != 0x0F:
            continue

        register = (word >> 16) & 31
        upper = (word & 0xFFFF) << 16

        for j in range(i + 1, min(i + 17, len(words))):
            instruction = words[j]

            op = instruction >> 26
            rs = (instruction >> 21) & 31
            rt = (instruction >> 16) & 31
            imm = instruction & 0xFFFF

            if rs != register:
                continue

            # ADDIU / DADDIU
            if op in (0x09, 0x19):
                signed = imm if imm < 0x8000 else imm - 0x10000
                address = (upper + signed) & 0xFFFFFFFF

            # ORI
            elif op == 0x0D:
                address = upper | imm

            else:
                continue

            if address == target:
                pc1 = TEXT_ADDRESS + i * 4
                pc2 = TEXT_ADDRESS + j * 4

                print(
                    f"Candidate: LUI=0x{pc1:08X} "
                    f"REF=0x{pc2:08X} "
                    f"register=${rt}"
                )

                count += 1

    print(f"Total candidates: {count}")
