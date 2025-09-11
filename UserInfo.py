import discord
import json

class UserInfo:
    user: discord.Member = None
    warnings: list = []
    achievements: list = []
    used_help = False

    def __init__(self, user: str, warnings: list, achievements: list, used_help: bool):
        self.user = user
        self.warnings = warnings
        self.achievements = achievements
        self.used_help = used_help

    def user_decoder(obj):
        if '__type__' in obj and obj['__type__'] == 'UserInfo':
            return UserInfo(obj['user'], obj['warnings'], obj['achievements'], obj['used_help'])
        return obj

class UserInfoEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, UserInfo):
            return {'__type__': 'UserInfo', 'user': obj.user, 'warnings': obj.warnings, 'achievements': obj.achievements, 'used_help': obj.used_help}
        return json.JSONEncoder.default(self, obj)