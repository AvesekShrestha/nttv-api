from ticket.application.shared.application_exception import ApplicationException

class AgentNotResponsible(ApplicationException) : 
    code: str = "AGENT_NOT_RESPONSIBLE"

    def __init__(self, message: str, status=400):
        super().__init__(message, status)
