AMINO_ACID_MASSES = [
    57, 71, 87, 97, 99, 101, 103, 113, 113, 114,
    115, 128, 128, 129, 131, 137, 147, 156, 163, 186
]

def CountPeptides(m):
    dp = [0] * (m + 1)
    dp[0] = 1

    for mass in range(1, m + 1):
        for amino_mass in AMINO_ACID_MASSES:
            if mass >= amino_mass:
                dp[mass] += dp[mass - amino_mass]

    return dp[m]


m = int(input())
print(CountPeptides(m))