from discord.ext import commands
from discord import app_commands
from UserInfo import UserInfo, UserInfoEncoder
from LifeKeeper import keep_alive
import discord
import logging
import dotenv
import random
import json
import os

#Run LifeKeeper
keep_alive()

#Loading all .env variables
dotenv.load_dotenv()
discord_token: str = os.getenv("DISCORD_TOKEN")

hello_channel_id: int = int(os.getenv("HELLO_CHANNEL_ID"))
goodbye_channel_id: int = int(os.getenv("GOODBYE_CHANNEL_ID"))

user_role_id: int = int(os.getenv("USER_ROLE_ID"))
genius_role_id: int = int(os.getenv("GENIUS_ROLE_ID"))

#Setting up things for a bot
handler = logging.FileHandler(
    filename='discord.log', 
    encoding='utf-8', 
    mode='w'
)
intents = discord.Intents.default()

#Setting up intents for a bot
intents.message_content = True
intents.members = True

#Placeholders for channels
hello_channel = None
goodbye_channel = None

#Users info
users_list = []

#Create bot
bot = commands.Bot(
    command_prefix='?', 
    intents=intents
)

#
#   Example of giving an achievement:
#   await add_achievement(interaction.user, "Test")
#

#On events
@bot.event
async def on_ready():
    print(f"{bot.user.name} is running!")
    try:
        synced_commands = await bot.tree.sync()
        print(f"Synced {len(synced_commands)} commands.")
    except Exception as ex:
        print(f"Got an exception: {ex}.")

@bot.event
async def on_member_join(member: discord.Member):
    try:
        hello_channel = bot.get_channel(hello_channel_id)

        if hello_channel:
            await hello_channel.send(f"Hi, {member.name}.")

            #Giving new member a role 'User'
            role: discord.Role = member.guild.get_role(user_role_id)
            if role is not None:
                await member.add_roles(role)

            print(f"{member.name} is entered!")
        else:
            print(f"Channel with ID: {hello_channel_id} doesn't exists!")
    except Exception as ex:
        print(f"Got an exception: {ex}.")

@bot.event
async def on_member_remove(member: discord.Member):
    try:
        goodbye_channel = bot.get_channel(goodbye_channel_id)

        if goodbye_channel:
            await goodbye_channel.send(f"Bye, {member.name}.")
            print(f"{member.name} is leaved!")
        else:
            print(f"Channel with ID: {goodbye_channel_id} doesn't exists!")
    except Exception as ex:
        print(f"Got an exception: {ex}.")


#Useful commands
@bot.tree.command(name='getinfo', description='Get info about bot')
async def get_info(interaction: discord.Interaction):
    embed = discord.Embed(
        title=bot.user.name,
        description='''
        Base created by BliX.
        (For commands use /help or look after writing /)
        ''',
        color=discord.Color.blue()
    )
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

@bot.tree.command(name='help', description='Get a list of commands')
async def help(interaction: discord.Interaction):
    embed = discord.Embed(
        title='Help',
        description='''
        Useful:
        /getinfo - Get current info about bot
        /help - Get list of commands

        For fun:
        /rps - Rock paper scissors
        /rnd [from] [to] - Get random number

        Achievements:
        /achievements - Get list of completed achievements
        /achievementshelp - Get help for achievements
        ''',
        color=discord.Color.yellow()
    )
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

@bot.tree.command(name='mhelp', description='Get a list of commands for moderators')
async def mhelp(interaction: discord.Interaction):
    embed = discord.Embed(
        title='Moderator help',
        description='''
        /ban [user] [reason] - Ban user
        /kick [user] [reason] - Kick user
        /warn [user] [reason] - Warn user (after 3 warns - kick, after 5 - ban)
        ''',
        color=discord.Color.yellow()
    )
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )


#For fun commands
@bot.tree.command(name='rps', description='Rock Paper Scissors')
@app_commands.describe(selected_item='Selected item (Rock, Paper or Scissors)')
async def rps(interaction: discord.Interaction, selected_item: str):
    if selected_item != 'Rock' and selected_item != 'Paper' and selected_item != 'Scissors':
        embed = discord.Embed(
            title='Error',
            description=f'''
            Something went wrong.
            Try again:)
            ''',
            color=discord.Color.red()
        )
        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )
    else:
        bot_item = ''
        result = ''
        color_of_message = None
        item_index = random.randint(0,2)

        if item_index == 0:
            bot_item = 'Rock'
        elif item_index == 1:
            bot_item = 'Paper'
        elif item_index == 2:
            bot_item = 'Scissors'


        if bot_item == selected_item:
            result = 'Tie!'
            color_of_message = discord.Color.dark_gray()
        elif (selected_item == 'Paper' and bot_item == 'Rock') or (selected_item == 'Rock' and bot_item == 'Scissors') or (selected_item == 'Scissors' and bot_item == 'Paper'):
            result = 'You won!'
            color_of_message = discord.Color.dark_green()
        else:
            result = 'You lost!'
            color_of_message = discord.Color.dark_red()

        embed = discord.Embed(
            title='Rock Paper Scissors',
            description=f'''
            You used: {selected_item}
            Bot used: {bot_item}

            {result}
            ''',
            color=color_of_message
        )
        await interaction.response.send_message(
            embed=embed
        )

@bot.tree.command(name='rnd', description='Get random number')
@app_commands.describe(number_from='Min number', number_to='Max number')
async def rnd(interaction: discord.Interaction, number_from: int, number_to: int):
    embed = discord.Embed(
        title='Random',
        description=f'''
        Your random number is...
        {random.randint(number_from, number_to)}
        ''',
        color=discord.Color.green()
    )
    await interaction.response.send_message(
        embed=embed
    )

#Achievements
@bot.tree.command(name='achievementshelp', description='Get help for achievements')
async def achievements_help(interaction: discord.Interaction):
    embed = discord.Embed(
        title='Achievements Help',
        description=f'''
        Your achievements:)
        ''',
        color=discord.Color.dark_gray()
    )
    #REMOVE IF YOU DON'T WANNA ADD AN ACHIVEMENT FOR COLLECTING ALL OTHER ACHIEVEMENTS!
    #START
    lock_genius_achievement(user=interaction.user)
    #END
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

@bot.tree.command(name='achievements', description='Get a list of completed achievements')
async def achievements(interaction: discord.Interaction):
    achievements_text = ''

    load_users_list()

    for user_info in users_list:
        if isinstance(user_info, UserInfo) and user_info.user == interaction.user.name:
            for achievement in user_info.achievements:
                achievements_text += achievement + '\n'

    embed = discord.Embed(
        title='Achievements',
        description=f'''
        {achievements_text}
        ''',
        color=discord.Color.yellow()
    )
    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

#Mod commands
@bot.tree.command(name='ban', description='Ban user')
@app_commands.describe(user='User to ban', reason='Reason for ban (can be None)')
async def ban(interaction: discord.Interaction, user: discord.Member, reason:str = None):
    try:
        await user.ban(
            reason=reason
        )
        await interaction.response.send_message(f'{user.mention} was banned because of: {reason}. Bye!' if reason else f'{user.mention} was banned. Bye!')
    except discord.HTTPException as ex:
        await interaction.response.send_message(f"An error occurred while trying to ban: {ex}")

@bot.tree.command(name='kick', description='Kick user')
@app_commands.describe(user='User to kick', reason='Reason for kick (can be None)')
async def ban(interaction: discord.Interaction, user: discord.Member, reason:str = None):
    try:
        await user.kick(
            reason=reason
        )
        await interaction.response.send_message(f'{user.mention} was kicked because of: {reason}. Bye!' if reason else f'{user.mention} was kicked. Bye!')
    except discord.HTTPException as ex:
        await interaction.response.send_message(f"An error occurred while trying to kick: {ex}")  

@bot.tree.command(name='warn', description='Warn user')
@app_commands.describe(user='User to warn', reason='Reason for warn (can be None)')
async def warn(interaction: discord.Interaction, user: discord.Member, reason: str = None):
    try:
        await warn_user(user, reason)
        await interaction.response.send_message(f'{user.mention} was warned for: {reason}.' if reason else f'{user.mention} was warned.')

        for user_info in users_list:
            if isinstance(user_info, UserInfo) and user.name == user_info.user:
                warnings = len(user_info.warnings)

                if warnings == 3:
                    await user.kick(
                        reason='Got 3 warns.'
                    )
                    await interaction.response.send_message(f'{user.mention} was kicked because of: Got 3 warns. Bye!')
                if warnings == 5:
                    await user.ban(
                        reason='Got 5 warns.'
                    )
                    await interaction.response.send_message(f'{user.mention} was banned because of: Got 5 warns. Bye!')
    except discord.HTTPException as ex:
        await interaction.response.send_message(f"An error occurred while trying to warn: {ex}") 

@bot.tree.command(name='removew', description='Remove warn from user')
@app_commands.describe(user='User to edit', warn='Warn to remove')
async def removew(interaction: discord.Interaction, user: discord.Member, warn: str = None):
    try:
        for user_info in users_list:
            if isinstance(user_info, UserInfo) and user.name == user_info.user:
                user_info.warnings.remove(warn)
                await interaction.response.send_message(f'{user.mention} brushed off: {warn}.')
                break
    except discord.HTTPException as ex:
        await interaction.response.send_message(f"An error occurred while trying to warn: {ex}") 

@bot.tree.command(name='check', description='Check an info about user (Warns and achievements)')
@app_commands.describe(user='User to check')
async def check(interaction: discord.Interaction, user: discord.Member):
    try:
        for user_info in users_list:
            if isinstance(user_info, UserInfo) and user.name == user_info.user:
                warns_text = ''
                achievements_text = ''

                for warn in user_info.warnings:
                    warns_text += warn + '\n'

                for achievement in user_info.achievements:
                    achievements_text += achievement + '\n'

                embed = discord.Embed(
                    title='Information',
                    description=f'''
                    Warns:
                    {warns_text}
                    Achievements:
                    {achievements_text}
                    ''',
                    color=discord.Color.dark_gray()
                )
                
                await interaction.response.send_message(
                    embed=embed,
                    ephemeral=True
                )
    except discord.HTTPException as ex:
        await interaction.response.send_message(f"An error occurred while trying to warn: {ex}") 

#Secret achievements (optional)
@bot.tree.command(name='getverysecretachievement', description='Gives secret achievement')
async def gvsa(interaction: discord.Interaction):
    embed = discord.Embed(
        title='Secret achievement',
        description='''
        Not bad but it's not the one you looking for:)
        ''',
        color=discord.Color.dark_gray()
    )

    await add_achievement(interaction.user, "(Not) A Secret")

    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

#Will activate after writing ?grsa and bot will reply in private messages
@bot.command(pass_context=True)
async def grsa(ctx):
    embed = discord.Embed(
        title='Secret achievement!',
        description='''
        Nice work! Don't tell anyone about this command!
        ''',
        color=discord.Color.yellow()
    )

    user = ctx.author
    await add_achievement(user, "(Not) A Secret")
    await user.send(embed=embed)

#Users info
def load_users_list():
    global users_list
    try:
        with open('users.json', 'r') as file:
            users_list = json.load(file, object_hook=UserInfo.user_decoder)
    except Exception as ex:
        users_list = []
        print(f"Got an exception: {ex}.")

async def warn_user(user: discord.Member, warning: str):
    load_users_list()
    in_list = False

    for user_item in users_list:
        if isinstance(user_item, UserInfo) and user.name == user_item.user:
            user_item.warnings.append(warning)
            in_list = True
            break

    if not in_list:
        users_list.append(UserInfo(
            user=user.name,
            warnings=[warning], 
            achievements=[],
            used_help=False
        ))

    try:
        with open('users.json', 'w') as file:
            json.dump(users_list, file, cls=UserInfoEncoder, indent=4)
    except Exception as ex:
        print(f"Got an exception: {ex}.")

    print(f"User {user.name} got a warning {warning}.")

async def add_achievement(user: discord.Member, achievement: str, is_genius_achievement = False):
    load_users_list()
    in_list = False

    for user_item in users_list:
        if isinstance(user_item, UserInfo) and user.name == user_item.user:
            contains = False

            for achievement_in_list in user_item.achievements:
                if achievement == achievement_in_list:
                    contains = True
                    break
            
            if not contains:
                user_item.achievements.append(achievement)

            #REMOVE IF YOU DON'T WANNA ADD AN ACHIVEMENT FOR COLLECTING ALL OTHER ACHIEVEMENTS!
            #START
            if len(user_item.achievements) == 9 and user_item.used_help == False and not is_genius_achievement:
                await add_achievement(user, "Genius!", True)
                role: discord.Role = user.guild.get_role(genius_role_id)
                if role is not None:
                    await user.add_roles(role)
            #END

            in_list = True
            break
    
    got_achievement = False

    if not in_list:
        got_achievement = True
        users_list.append(UserInfo(
            user=user.name,
            warnings=[], 
            achievements=[achievement],
            used_help=False
        ))

    try:
        with open('users.json', 'w') as file:
            json.dump(users_list, file, cls=UserInfoEncoder, indent=4)
    except Exception as ex:
        print(f"Got an exception: {ex}.")

    if got_achievement:
        print(f"User {user.name} got a achievement {achievement}.")

#REMOVE IF YOU DON'T WANNA ADD AN ACHIVEMENT FOR COLLECTING ALL OTHER ACHIEVEMENTS!
#START
async def lock_genius_achievement(user: discord.Member):
    load_users_list()
    in_list = False

    for user_item in users_list:
        if isinstance(user_item, UserInfo) and user.name == user_item.user:
            user_item.used_help = True
            in_list = True
            break
    
    if not in_list:
        users_list.append(UserInfo(
            user=user.name,
            warnings=[], 
            achievements=[],
            used_help=True
        ))

    try:
        with open('users.json', 'w') as file:
            json.dump(users_list, file, cls=UserInfoEncoder, indent=4)
    except Exception as ex:
        print(f"Got an exception: {ex}.")
#END

bot.run(token=discord_token, log_handler=handler, log_level=logging.DEBUG)
