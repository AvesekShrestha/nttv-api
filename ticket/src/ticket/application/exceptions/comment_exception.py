from ticket.application.shared.application_exception import ApplicationException

class TicketCommentNotFound(ApplicationException) : 
    code: str = "TICKET_COMMENT_NOT_FOUND"

    def __init__(self, message: str, status=404):
        super().__init__(message, status)


class InvalidComment(ApplicationException) : 
    code: str = "INVALID_COMMENT"

    def __init__(self, message: str, status=400):
        super().__init__(message, status)

