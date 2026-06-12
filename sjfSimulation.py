import json
import os

#funkcja do otwierania pliku
def loadTasks(filePath):
    if not os.path.exists(filePath):
        raise FileNotFoundError(f"nie znaleziono pliku: {filePath} ")
    with open(filePath, "r", encoding="utf-8") as f:
        return json.load(f)

#funkcja do uruchomienia symulacji
def runSimulation(tasks):

    currentTime = 0
    simulationResults = []
    ganttChart = []

    totalWaitingTime = 0
    totalTurnaroundTime = 0

    tasksKopia = []
    for t in tasks:
        tasksKopia.append({
            "tasksId": t["tasksId"],
            "arrivalTime": t["arrivalTime"],
            "burstTime": t["burstTime"],
            "completed": False
        })

    numTasks = len(tasksKopia)
    completedCount = 0

    while completedCount < numTasks:

        #sprawdzanie które procesy już weszły do procesora
        availableTasks = []
        for t in tasksKopia:
            if not t["completed"] and t["arrivalTime"] <= currentTime:
                availableTasks.append(t)

        if availableTasks:
            #główny element SJF - sortowanie po czasie potrzebnym do przetworzenia
            availableTasks.sort(key=lambda x: x["burstTime"])
            chosenTask = availableTasks[0]

            taskId = chosenTask["tasksId"]
            arrival = chosenTask["arrivalTime"]
            burst = chosenTask["burstTime"]

            startTime = currentTime
            endTime = startTime + burst
            currentTime = endTime

            chosenTask["completed"] = True
            completedCount += 1

            waitingTime = startTime - arrival
            turnaroundTime = endTime - arrival

            totalWaitingTime += waitingTime
            totalTurnaroundTime += turnaroundTime

            taskReport = {
                "taskId": taskId,
                "startTime": startTime,
                "endTime": endTime,
                "waitingTime": waitingTime,
                "turnaroundTime": turnaroundTime
            }

            simulationResults.append(taskReport)
            ganttChart.append(f"| {taskId} ({startTime} - {endTime}) ")

        else:
            notCompleted = [t for t in tasksKopia if not t["completed"]]
            nextArrival = min(t["arrivalTime"] for t in notCompleted)

            ganttChart.append(f"| IDLE ({currentTime} - {nextArrival}) ")
            currentTime += nextArrival

    ganttChartStr = "".join(ganttChart)
    numTasks = len(tasks)

    avgWaitingTime = totalWaitingTime / numTasks if numTasks > 0 else 0
    avgTurnaroundTime = totalTurnaroundTime / numTasks if numTasks > 0 else 0

    return simulationResults, ganttChartStr, avgWaitingTime, avgTurnaroundTime

#funkcja do generowania i zapisu pliku raportu
def saveReport(results, gantt, avgWait, avgTurnaround, outputFile):
    with open(outputFile, "w", encoding="utf-8") as f:
        f.write("wykres Gantta: \n")
        f.write("".join(gantt) + "\n\n")
        f.write(f"{'zadanie':<15}{'rozpoczęcie':<15}{'zakonczenie':<15}{'oczekiwanie':<15}{'przetwarzanie':<15}\n")
        f.write("-" * 75 + "\n")
        for r in results:
            f.write(
                f"{r['taskId']:<15}{r['startTime']:<15}{r['endTime']:<15}{r['waitingTime']:<15}{r['turnaroundTime']:<15}\n")
        f.write("-" * 75 + "\n\n")
        f.write(f"średni czas oczekiwania: {avgWait:.2f}\n")
        f.write(f"średni czas przetwarzania: {avgTurnaround}\n")

if __name__ == "__main__":

    #dane do symulacji 1
    inputFile = "tasksFcfsSjf.json"
    outputFile = "sjfRaport.txt"

    #dane do symulacji 2
    inputFile2 = "tasksFcfsSjf2.json"
    outputFile2 = "sjfRaport2.txt"

    try:

        # ----------symulacja 1 ---------------------
        pulaZadan = loadTasks(inputFile)
        wyniki, osCzasu, srOczekiwanie, srObrot = runSimulation(pulaZadan)
        saveReport(wyniki, osCzasu, srOczekiwanie, srObrot, outputFile)

        print(f"\n symulacja 1 zakonczona pomyslnie")
        print(f"oś czasu SJF: {osCzasu}")
        print(f"średni czas oczekiwania: {srOczekiwanie:.2f}")
        print(f"raport zapisany w pliku: {outputFile}")


        # ----------symulacja 2 ---------------------
        pulaZadan2 = loadTasks(inputFile2)
        wyniki2, osCzasu2, srOczekiwanie2, srObrot2 = runSimulation(pulaZadan2)
        saveReport(wyniki2, osCzasu2, srOczekiwanie2, srObrot2, outputFile2)

        print(f"\n symulacja 2 zakonczona pomyslnie")
        print(f"oś czasu SJF: {osCzasu2}")
        print(f"średni czas oczekiwania: {srOczekiwanie2:.2f}")
        print(f"raport zapisany w pliku: {outputFile2}")

    except FileNotFoundError as e:
        print(f"błąd: {e} ")