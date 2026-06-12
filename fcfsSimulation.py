import json
import os

#funkcja do otwierania pliku
def loadTasks(filePath):
    if not os.path.exists(filePath):
        raise FileNotFoundError(f'plik {filePath} nie istnieje')
    with open(filePath, "r", encoding="utf-8") as f:
        return json.load(f)

#funkcja symulacji
def runSimulation(tasks):
    #główny elementu algorytmu FCFS - sortowanie po czasie przybycia
    tasks.sort(key=lambda x: x["arrivalTime"])

    currentTime = 0
    simulationResults = []
    ganttChart = []

    totalWaitingTime = 0
    totalTurnaroundTime = 0

    #pętla do przejścia po każdym zadaniu z listy
    for task in tasks:
        taskId = task["tasksId"]
        arrival = task["arrivalTime"]
        burst = task["burstTime"]

        if currentTime < arrival:
            currentTime = arrival

        startTime = currentTime
        endTime = startTime + burst
        currentTime = endTime

        waitingTime = startTime - arrival
        turnaroundTime = endTime - arrival

        totalWaitingTime += waitingTime
        totalTurnaroundTime += turnaroundTime

        taskReport = {
            "taskId": taskId,
            "startTime": startTime,
            "endTime": endTime,
            "waitingTime": waitingTime,
            "turnaroundTime": turnaroundTime,
        }

        simulationResults.append(taskReport)

        ganttChart.append(f"| {taskId} ({startTime}-{endTime}) ")


    ganttChartStr = "".join(ganttChart)
    numTasks = len(tasks)

    #obliczanie średniego czasu oczekiwania i przetwarzania
    avgWaitingTime = totalWaitingTime / numTasks if numTasks > 0 else 0
    avgTurnaroundTime = totalTurnaroundTime / numTasks if numTasks > 0 else 0

    return simulationResults, ganttChartStr, avgWaitingTime, avgTurnaroundTime


#funkcja do generowania i zapisu pliku raportu
def saveReport(results, gantt, avgWait, avgTurnaround, outputPath):

    with open(outputPath, "w", encoding="utf-8") as f:
        f.write("wykres Gantta: \n")
        f.write("".join(gantt) + "\n\n")
        f.write(f"{'zadanie':<15}{'rozpoczęcie':<15}{'zakonczenie':<15}{'oczekiwanie':<15}{'przetwarzanie':<15}\n")
        f.write("-" * 75 + "\n")
        for r in results:
            f.write(f"{r['taskId']:<15}{r['startTime']:<15}{r['endTime']:<15}{r['waitingTime']:<15}{r['turnaroundTime']:<15}\n")
        f.write("-" * 75 + "\n\n")
        f.write(f"średni czas oczekiwania: {avgWait:.2f}\n")
        f.write(f"średni czas przetwarzania: {avgTurnaround}\n")


if __name__ == "__main__":

    #dane do symulacji 1
    inputFile = "tasksFcfsSjf.json"
    outputFile = "fcfsRaport.txt"

    #dane do symulacji 2
    inputFile2 = "tasksFcfsSjf2.json"
    outputFile2 = "fcfsRaport2.txt"

    try:

        # -------------- symulacja 1----------------------
        pulaZadan = loadTasks(inputFile)
        wyniki, osCzasu, srOczekiwanie, srObrot = runSimulation(pulaZadan)
        saveReport(wyniki, osCzasu, srOczekiwanie, srObrot, outputFile)

        print(f"\nsymulacja 1 zakończona pomyślnie")
        print(f'oś czasu: {osCzasu}')
        print(f"średni czas oczekiwania: {srOczekiwanie:2f}")
        print(f"raport zapisany w pliku: {outputFile}")


        # -------------- symulacja 2 --------------------------
        pulaZadan2 = loadTasks(inputFile2)
        wyniki2, osCzasu2, srOczekiwanie2, srObrot2 = runSimulation(pulaZadan2)
        saveReport(wyniki2, osCzasu2, srOczekiwanie2, srObrot2, outputFile2)

        print(f"\nsymulacja 2 zakończona pomyślnie")
        print(f'oś czasu: {osCzasu2}')
        print(f"średni czas oczekiwania: {srOczekiwanie2:2f}")
        print(f"raport zapisany w pliku: {outputFile2}")

    except FileNotFoundError as e:
        print(f"bład: {e}")