AMINO_ACID_MASSES = [
    57, 71, 87, 97, 99, 101, 103, 113, 114,
    115, 128, 129, 131, 137, 147, 156, 163, 186
]
MASS_TO_AMINO = {
    57: "G", 71: "A", 87: "S", 97: "P",
    99: "V", 101: "T", 103: "C", 113: "I",
    114: "N", 115: "D", 128: "K", 129: "E",
    131: "M", 137: "H", 147: "F", 156: "R",
    163: "Y", 186: "W"
}
def Mass(peptide):
    return sum(peptide)

def ParentMass(Spectrum):
    return max(Spectrum)

def EXPAND(Peptides):
    new_peptides = set()
    for peptide in Peptides:
        for mass in AMINO_ACID_MASSES:
            new_peptides.add(peptide + (mass,))

    return new_peptides

def linear_spectrum(peptide):
    spectrum = [0]
    for i in range(len(peptide)):
        mass = 0
        for j in range (i, len(peptide)):
            mass += peptide[j]
            spectrum.append(mass)

    return sorted(spectrum)

def Cyclospectrum(peptide):
    n = len(peptide)
    if n == 0:
        return [0]
    spectrum = [0]
    total_mass = Mass(peptide)
    doubled = peptide + peptide
    for i in range(n):
        mass = 0
        for length in range(1,n):
            mass += doubled[i + length - 1]
            spectrum.append(mass)
    spectrum.append(total_mass)

    return sorted(spectrum)

def Consistent(peptide, Spectrum):

    theoretical = linear_spectrum(peptide)
    remaining = list(Spectrum)

    for mass in theoretical:
        if mass in remaining:
            remaining.remove(mass)
        else:
            return False
        
    return True

def CYCLOPEPTIDESEQUENCING(Spectrum):
    Peptides = {()}
    result = []
    while Peptides:
            Peptides = EXPAND(Peptides)

            for peptide in Peptides.copy():

                if Mass(peptide) == ParentMass(Spectrum):
                    if Cyclospectrum(peptide) == sorted(Spectrum):
                        result.append(peptide)

                    Peptides.remove(peptide)

                elif not Consistent(peptide, Spectrum):
                    Peptides.remove(peptide)

    return result


Spectrum = list(map(int, input().split()))

result = CYCLOPEPTIDESEQUENCING(Spectrum)
sequences = []

for peptide in result:
    sequence = ""
    for mass in peptide:
        sequence += MASS_TO_AMINO[mass]
    sequences.append(sequence)

print(min(sequences))

