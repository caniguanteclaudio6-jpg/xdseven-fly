import discord
from discord.ext import commands, tasks
import asyncio
import json
import os

OWNER_ID_RAW = os.getenv("OWNER_ID")
OWNER_ID = int(OWNER_ID_RAW) if OWNER_ID_RAW else None
DELETE_DELAY = 5

class SelfVC(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.guild_id = None
        self.channel_id = None
        self.active = False

    async def delete_msg(self, msg):
        await asyncio.sleep(DELETE_DELAY)
        try:
            await msg.delete()
        except:
            pass

    async def send_voice_state(self, guild_id, channel_id):
        ws = self.bot._connection.ws
        if not ws:
            return

        payload = {
            "op": 4,
            "d": {
                "guild_id": guild_id,
                "channel_id": channel_id,
                "self_mute": True,
                "self_deaf": True
            }
        }

        await ws.send(json.dumps(payload))

    @commands.command(name="nvc")
    async def nvc(self, ctx):
        if OWNER_ID and ctx.author.id != OWNER_ID:
            return

        if not ctx.author.voice or not ctx.author.voice.chan+++nel:
            return

        vc = ctx.author.voice.channel

        self.guild_id = ctx.guild.id
        self.channel_id = vc.id
        self.active = True

        await self.send_voice_state(self.guild_id, self.channel_id)

        try:
            await ctx.author.edit(voice_channel=None)
        except:
            pass

        if not self.watchdog.is_running():
            self.watchdog.start()

        msg = await ctx.send("👍🏻")
        asyncio.create_task(self.delete_msg(msg))

    @commands.command(name="stop")
    async def stop(self, ctx):
        if OWNER_ID and ctx.author.id != OWNER_ID:
            return

        self.active = False

        if self.watchdog.is_running():
            self.watchdog.cancel()

        if self.guild_id:
            await self.send_voice_state(self.guild_id, None)

        self.guild_id = None
        self.channel_id = None

        msg = await ctx.send("⛔️")
        asyncio.create_task(self.delete_msg(msg))

    @tasks.loop(seconds=60)
    async def watchdog(self):
        if not self.active:
            return
        await self.send_voice_state(self.guild_id, self.channel_id)

    @watchdog.before_loop
    async def before_watchdog(self):
        await self.bot.wait_until_ready()

async def setup(bot):
    await bot.add_cog(SelfVC(bot))