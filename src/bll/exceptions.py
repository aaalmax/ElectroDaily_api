class BLLException(Exception):
    pass


class ScheduleItemNotFoundException(BLLException):
    pass


class InvalidScheduleDataException(BLLException):
    pass


class UnauthorizedException(BLLException):
    pass


class ForbiddenException(BLLException):
    pass


class ConflictException(BLLException):
    pass


class UserNotFoundException(BLLException):
    pass


class GroupNotFoundException(BLLException):
    pass


class TeacherNotFoundException(BLLException):
    pass


class DisciplineNotFoundException(BLLException):
    pass


class AuditoriumNotFoundException(BLLException):
    pass


class DepartmentNotFoundException(BLLException):
    pass
