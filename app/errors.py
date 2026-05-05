class RobotNotConnectedError(Exception):
    pass


class RobotAlreadyConnectedError(Exception):
    pass


class ActionNotSupportedError(Exception):
    def __init__(self, action: str, available: list[str]):
        super().__init__(f"Action '{action}' not supported")
        self.action = action
        self.available = available


class SDKError(Exception):
    def __init__(self, sdk_code: int, detail: str = "SDK returned error"):
        super().__init__(detail)
        self.sdk_code = sdk_code
