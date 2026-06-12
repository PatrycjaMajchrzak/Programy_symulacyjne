import json
import os

#funkcja do otwierania pliku
def loadPages(filePath):
    if not os.path.exists(filePath):
        raise FileNotFoundError(f"nie znaleziono pliku: {filePath} ")
    with open(filePath, "r", encoding="utf-8") as f:
        return json.load(f)

#funkcja do uruchumienia symulacji
def runSimulation(requests, numFrames=3):
    frames = []
    pageFaults = 0
    pageHits = 0
    historyLog = []

    for step, req in enumerate(requests):
        pId = req["pageID"]
        currentStep = step + 1

        #sprawdzenie czy strony jest już w ramkach
        hitIndex = next((i for i, f in enumerate(frames) if f['pageID'] == pId), None)

        if hitIndex is not None:
            pageHits += 1
            status = "HIT"
            frames[hitIndex]['lastUsed'] = currentStep

        else:
            pageFaults += 1
            status = "FAULT"

            newFrame = {'pageID': pId, 'lastUsed': currentStep}

            if len(frames) < numFrames:
                frames.append(newFrame)
            else:
                #wyznaczanie id strony do wyrzucenia
                victimFrame = min(frames, key=lambda x: x['lastUsed'])
                victimIndex = frames.index(victimFrame)
                frames[victimIndex] = newFrame

        currentRamState = [f"{f['pageID']}(T{f['lastUsed']})" for f in frames]

        while len(currentRamState) < numFrames:
            currentRamState.append("[pusta]")

        historyLog.append({
            'krok': currentStep,
            'strona': pId,
            'status': status,
            'stan pamieci RAM': " | ".join(currentRamState)
        })
    return historyLog, pageFaults, pageHits

#funkcja do generowania i zapisu pliku raportu
def saveReport(history, faults, hits, outputPath):
    total = faults + hits
    faultRate = (faults / total) * 100 if total > 0 else 0

    with open(outputPath, "w", encoding="utf-8") as f:
        f.write("raport LRU \n\n")
        f.write(f"{'krok':<6}{'strona':<8}{'status':<10}{'zawartosc ramek RAM':<50}\n")
        f.write("-" * 85 + "\n")
        for h in history:
            f.write(f"{h['krok']:<6}{h['strona']:<8}{h['status']:<10}{h['stan pamieci RAM']:<50}\n")
        f.write("-" * 85 + "\n")
        f.write(f"ogólna liczba odwołań: {total}\n")
        f.write(f"liczba traień: {hits}\n")
        f.write(f"liczba błędów: {faults}\n")
        f.write(f"współczynnik błędów: {faultRate}\n")


if __name__ == "__main__":
    #dane do symulacji
    inputFile = "pagesFifoLru.json"
    outputFile = "lruRaport.txt"

    try:
        #------------ symulacja ------------------
        odwolania = loadPages(inputFile)
        historia, bledy, trafienia = runSimulation(odwolania)
        saveReport(historia, bledy, trafienia, outputFile)

        print("symulacja zakończona sukcesem")
        print(f"raport zapisany w pliku: {outputFile}")

    except FileNotFoundError as e:
        print(f"błąd {e}")