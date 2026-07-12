from queue import Queue

status_queue = Queue()

DEFAULT_STATUS = {
    "Search Agent": "Waiting",
    "PDF Parser": "Waiting",
    "Vector Store": "Waiting",
    "Literature Review": "Waiting",
    "Cross Paper": "Waiting",
    "Research Gap": "Waiting",
    "Pipeline": "Waiting",
}

current_status = DEFAULT_STATUS.copy()


def reset():

    global current_status

    current_status = DEFAULT_STATUS.copy()

    while not status_queue.empty():
        status_queue.get()

    for agent, status in current_status.items():
        status_queue.put({
            "agent": agent,
            "status": status
        })


def publish(agent, status):

    current_status[agent] = status

    status_queue.put({
        "agent": agent,
        "status": status
    })