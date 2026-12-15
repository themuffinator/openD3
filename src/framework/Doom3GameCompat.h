/*
===========================================================================

openD3 GPL Source Code
Copyright (C) 2026 DarkMatter Productions

This file is part of the openD3 GPL Source Code.

openD3 Source Code is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

openD3 Source Code is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with openD3 Source Code.  If not, see <http://www.gnu.org/licenses/>.

===========================================================================
*/

#ifndef __DOOM3_GAME_COMPAT_H__
#define __DOOM3_GAME_COMPAT_H__

/*
===============================================================================

	Engine-side answers for idGame/idGameEdit services that upstream openD3's
	engine calls but Doom 3's game API (src/game/Game.h) does not export.

	The retained screens, the multiplayer ban list and the background-save
	guard ask the Quake 4 game module for state Doom 3's game never publishes.
	These shims keep upstream's call sites intact and answer as an unextended
	Doom 3 game would: no retained-menu state, no ban list, and no cinematic
	veto beyond the game's own save checks. Re-enabling any of them is game
	API design work, not a runtime option (docs/dev/doom3-rebase.md, gate D9).

===============================================================================
*/

class idUserInterface;

extern void OpenD3_PopulateBanList( idUserInterface *gui );
extern void OpenD3_RemoveGuidFromBanList( const char *guid );
extern bool OpenD3_IsGuidBanned( const char *guid );

// Engine-side feed for retained pause screen playtime (GAME-04) and levelshot
// precaching without extending Doom 3's GAME_API_VERSION 8.
static ID_INLINE void Doom3Game_HandleMainMenuCommands( const char *menuCommand, idUserInterface *gui ) {
	if ( menuCommand == NULL || gui == NULL || cvarSystem == NULL ) {
		return;
	}
	if ( !idStr::Icmp( menuCommand, "retainedPauseState" ) ) {
		const int missionSeconds = cvarSystem->GetCVarInteger( "g_missionPlaySeconds" );
		const int totalSeconds = cvarSystem->GetCVarInteger( "g_totalPlaySeconds" );
		if ( missionSeconds >= 0 ) {
			gui->SetStateInt( "pause_mission_seconds", missionSeconds );
		}
		if ( totalSeconds >= 0 ) {
			gui->SetStateInt( "pause_total_seconds", totalSeconds );
		}
		return;
	}
	if ( !idStr::Icmp( menuCommand, "retainedLevelImages" ) ) {
		const char *mapName = cvarSystem->GetCVarString( "si_map" );
		if ( mapName != NULL && mapName[0] != '\0' ) {
			idStr base( mapName );
			base.BackSlashesToSlashes();
			base.StripPath();
			base.StripFileExtension();
			if ( !base.IsEmpty() ) {
				gui->SetStateString( "level_image_0", va( "guis/assets/splash/%s", base.c_str() ) );
				gui->SetStateInt( "level_image_count", 1 );
			}
		}
		return;
	}
}

// Both src/game and src/d3xp keep g_inCinematicState aligned with
// gameLocal.inCinematic so save guards and mobile touch controls honor cinematics
// without extending GAME_API_VERSION 8.
static ID_INLINE bool Doom3Game_InCinematic( void ) {
	return cvarSystem != NULL && cvarSystem->GetCVarBool( "g_inCinematicState" );
}

// Engine-side multiplayer ban list backed by bans.cfg (GAME-08).
static ID_INLINE void Doom3Game_PopulateBanList( idUserInterface *gui ) {
	OpenD3_PopulateBanList( gui );
}

static ID_INLINE void Doom3Game_RemoveGuidFromBanList( const char *guid ) {
	OpenD3_RemoveGuidFromBanList( guid );
}

// Doom 3's idGameEdit has no game clock query; diagnostics report -1.
static ID_INLINE int Doom3GameEdit_GetGameTime( void ) {
	return -1;
}

#endif /* !__DOOM3_GAME_COMPAT_H__ */
