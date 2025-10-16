import os
import discord
import asyncio
from dotenv import load_dotenv
from datetime import datetime, UTC


load_dotenv()  # Load the environment variables from .env file

intents = discord.Intents.all()  # Enable all intents

bot = discord.Client(intents=intents)
prefix = os.getenv("PREFIX")

start_time = datetime.now(UTC)  # Record the bot's start time

async def set_bot_status():
    activity_type = discord.ActivityType.watching
    activity_name = "📌 !help  ✅ TheAhsan.com"
    await bot.change_presence(activity=discord.Activity(type=activity_type, name=activity_name))

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user.name} ({bot.user.id})")
    await set_bot_status()

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.content.startswith(prefix):  
        command = message.content[len(prefix):].lower()

        if command == "clear emojis":
            if message.author.guild_permissions.administrator:  # Check if the user has admin permissions
                await remove_emojis(message.guild, message.channel)
            else:
                await message.channel.send("```❌ You don't have the required permissions to run this command.```")
                
        elif command == "help":
            await send_help_embed(message.channel)

        elif command == "clear invites":
            if message.author.guild_permissions.administrator:  # Check if the user has admin permissions
                await clear_invites(message.guild, message.channel)
            else:
                await message.channel.send("```❌ You don't have the required permissions to run this command.```")
                
        elif command == "stats":
            await send_bot_stats(message.channel)
            
        else:
            await handle_invalid_command(message.channel)


async def remove_emojis(guild, channel):
    emojis = guild.emojis
    total_emojis = len(emojis)
    
    embed = discord.Embed(title="Confirmation", description=f"There are {total_emojis} emojis in this server. Are you sure you want to delete?", color=0xFF5733)
    message = await channel.send(embed=embed)
    
    await message.add_reaction("✅")
    await message.add_reaction("❌")

    def check(reaction, user):
        return user != bot.user and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == message.id

    try:
        reaction, user = await bot.wait_for('reaction_add', timeout=60.0, check=check)
    except asyncio.TimeoutError:
        await channel.send("```⏱️ Timed out. Please try again.```")
        return
    
    if str(reaction.emoji) == "✅":
        await message.clear_reactions()

        embed = discord.Embed(title="🗑️  Removing Emojis", description="0% complete.", color=0x1f96bb)
        progress_message = await channel.send(embed=embed)
        
        for i, emoji in enumerate(emojis, 1):
            await emoji.delete()
            await asyncio.sleep(1)
            
            percentage = (i/total_emojis) * 100
            embed.description = f"{percentage:.2f}% complete."
            await progress_message.edit(embed=embed)

        await progress_message.edit(content="> ✅ Successfully removed all emojis!", embed=None)
    elif str(reaction.emoji) == "❌":
        await channel.send("> 🚩 Emoji removal process cancelled!")


async def clear_invites(guild, channel):
    invites = await guild.invites()
    total_invites = len(invites)

    embed = discord.Embed(title="Confirmation", description=f"There are {total_invites} invites in this server. Are you sure you want to delete?", color=0xFF5733)
    message = await channel.send(embed=embed)

    await message.add_reaction("✅")
    await message.add_reaction("❌")

    def check(reaction, user):
        return user != bot.user and str(reaction.emoji) in ["✅", "❌"] and reaction.message.id == message.id

    try:
        reaction, user = await bot.wait_for('reaction_add', timeout=60.0, check=check)
    except asyncio.TimeoutError:
        await channel.send("```⏱️ Timed out. Please try again.```")
        return

    if str(reaction.emoji) == "✅":
        await message.clear_reactions()

        embed = discord.Embed(title="🗑️ Removing Invites", description="0% complete.", color=0x1f96bb)
        progress_message = await channel.send(embed=embed)

        for i, invite in enumerate(invites, 1):
            await invite.delete()
            await asyncio.sleep(1)  # Cooldown for 1 second before removing the next invite

            percentage = (i/total_invites) * 100
            embed.description = f"{percentage:.2f}% complete."
            await progress_message.edit(embed=embed)

        await progress_message.edit(content="> ✅ Successfully removed all invites!", embed=None)
    elif str(reaction.emoji) == "❌":
        await channel.send("> 🚩 Invite removal process cancelled!")



async def send_bot_stats(channel):
    """Send bot uptime and latency."""
    uptime = datetime.now(UTC) - start_time
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    days, hours = divmod(hours, 24)
    uptime_string = f"{days}d, {hours}h, {minutes}m, {seconds}s"

    latency = round(bot.latency * 1000)  # Convert latency from seconds to milliseconds

    embed = discord.Embed(
        title="__🤖 Bot Status 🤖__",
        color=0x00FF00
    )
    embed.add_field(name="\u200a", value="\n", inline=True)  # Add reduced spacing field
    embed.add_field(name='🏓 Latency', value=f'```{latency}ms```', inline=False)
    embed.add_field(name="\u200a", value="\n", inline=True)  # Add reduced spacing field
    embed.add_field(name="⏳ Uptime", value=f"```{uptime_string}```", inline=False)
    embed.add_field(name="\u200a", value="\n", inline=True)  # Add reduced spacing field
    embed.set_footer(text="✅  Created by TheAhsan.com")

    await channel.send(embed=embed)




async def send_help_embed(channel):
    embed = discord.Embed(title="Bot Commands", color=0x1f96bb)
    embed.add_field(name=f"😇  {prefix}clear emojis", value="```Remove all server emojis.```", inline=False)
    embed.add_field(name="\u200a", value="\n", inline=False)
    embed.add_field(name=f"📨  {prefix}clear invites", value="```Remove all running invites from the server.```", inline=False)
    embed.add_field(name="\u200a", value="\n", inline=False)
    embed.add_field(name=f"🤖  {prefix}stats", value="```Check Bot's uptime and latency.```", inline=False)
    embed.add_field(name="\u200a", value="\n", inline=False)
    embed.add_field(name=f"ℹ️   {prefix}help", value="```To Show all help commands```", inline=False)
    embed.set_footer(text="✅  Created by TheAhsan.com")
    await channel.send(embed=embed)

async def handle_invalid_command(channel):
    error_message = await channel.send("Invalid command or wrong command usage. Please use `!help` for a list of available commands.")

TOKEN = os.getenv("TOKEN")


@bot.event
async def on_disconnect():
    print(f"Bot has disconnected at {datetime.now(UTC)}!")

@bot.event
async def on_resumed():
    print(f"Bot has reconnected at {datetime.now(UTC)}!")

if __name__ == "__main__":  # Ensure this block runs only if the script is the main module.
    try:
        bot.run(TOKEN, reconnect=True)
    except Exception as e:
        print(f"Error encountered: {e}")
