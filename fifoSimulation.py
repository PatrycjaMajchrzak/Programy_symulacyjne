import json
import os

#funkcja do otwierania pliku
def loadPages(filePath):
    if not os.path.exists(filePath):
        raise FileNotFoundError(f"nie znaleziono pliku: {filePath} ")
    with open(filePath, "r", encoding="utf-8") as f:
        return json.load(f)

#funkcja do uruchomienia symulacji
def runSimulation(requests, numFrames=3):

    frames = []
    clockPointer = 0

    pageFaults = 0
    pageHits = 0
    historyLog = []

    for step, req in enumerate(requests):
        pId = req["pageID"]
        isWrite = req["isWrite"]

        #sprawdzenie czy strony jest już w ramkach
        hitIndex = next((i for i, f in enumerate(frames) if f['pageID'] == pId), None)

        if hitIndex is not None:
            pageHits += 1
            frames[hitIndex]['R'] = 1
            if isWrite:
                frames[hitIndex]['M'] = 1
            status = "HIT"
        else:
            pageFaults += 1
            status = "FAULT"

            newFrame = {'pageID': pId, 'R': 1, 'M': 1 if isWrite else 0}

            if len(frames) < numFrames:
                frames.append(newFrame)

            else:
                #poszukiwanie id strony do wyrzucenia
                victimIndex = None

                while victimIndex == None:

                    for _ in range(numFrames):
                        idx = clockPointer
                        if frames[idx]['R'] == 0 and frames[idx]['M'] == 0:
                            victimIndex = idx
                            break
                        clockPointer = (clockPointer + 1) % numFrames

                    if victimIndex is not None:
                        break

                    for _ in range(numFrames):
                        idx = clockPointer
                        if frames[idx]['R'] == 0 and frames[idx]['M'] == 1:
                            victimIndex = idx
                            break
                        frames[idx]['R'] = 0
                        clockPointer = (clockPointer + 1) % numFrames


                frames[victimIndex] = newFrame
                clockPointer = (clockPointer + 1) % numFrames

        currentRamState = [f"{f['pageID']}(R{f['R']}M{f['M']}) " for f in frames]

        while len(currentRamState) < numFrames:
            currentRamState.append("[pusta]")

        historyLog.append({
            "krok": step + 1,
            "strona": pId,
            "typ": "zapis (W)" if isWrite else "odczyt (R)",
            "status": status,
            "stan pamieci RAM": " | ".join(currentRamState)
        })
    return historyLog, pageFaults, pageHits


#funkcja do generowania i zapisu pliku raportu
def saveReport(history, faults, hits, outputFile):
    total = faults + hits
    faultRate = (faults / total) * 100 if total > 0 else 0

    with open(outputFile, "w", encoding="utf-8") as f:
        f.write("raport FIFO v2 \n\n")
        f.write(f"{'krok':<6}{'strona':<8}{'operacja':<15}{'status':<10}{'zawartosc ramek RAM (stan R i M)':<50}\n")
        f.write("-" * 95 + "\n\n")
        for h in history:
            f.write(f"{h['krok']:<6}{h['strona']:<8}{h['typ']:<15}{h['status']:10}{h['stan pamieci RAM']:<50}\n")
        f.write("-" * 95 + "\n\n")
        f.write(f"ogolna liczba odwołań: {total}\n")
        f.write(f"liczba trafień: {hits}\n")
        f.write(f"liczba błędó strona: {faults}\n")
        f.write(f"współczynnik błędów: {faultRate:.2f}%\n")


if __name__ == "__main__":
    #dane do symulacji
    inputFile = "pagesFifoLru.json"
    outputFile = "fifoRaport.txt"

    try:
        #-------------symulacja -----------------------------
        odwolania = loadPages(inputFile)
        liczbaRamek = 3
        historia, bledy, trafienia = runSimulation(odwolania, numFrames=liczbaRamek)
        saveReport(historia, bledy, trafienia, outputFile)

        print("symulacja zakończona sukcesem")
        print(f"błędy stron: {bledy}")
        print(f"raport zapisany do pliku: {outputFile}")
    except FileNotFoundError as e:
        print("błąd: {e}")