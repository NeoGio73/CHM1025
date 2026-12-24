// Every sound here is a recording of something real, cut and layered from public-domain (CC0) sources. The files are in
// public/audio/sfx/ and ../../CREDITS.md lists every recording. Dr. Kessler's tapes are separate (src/voice.js).
// - Geiger counter: the click of a real civil-defense counter from about 1960. The game only decides when. The clicks
//   come at random, and their average rate follows the dose rate.
// - Doors, terminals, the chair and the rest play from the place where they happen, and each room adds its own echo
//   (computed from the room's size in src/level.js and hard, painted concrete).
// - The files load once the title screen is up. A sound that has not arrived is skipped, except the counter's click: the
//   player needs that one, so it has a plain stand-in.

const TAKES = { click: 3, step_tile: 12, step_conc: 10, step_lino: 10, door: 3, good: 2, bad: 2, torch_on: 2, torch_off: 2, chair_back: 5, chair_fwd: 5, drip: 4, bang: 2, settle: 3 }; // more than one take, so nothing repeats exactly
const SINGLE = [ 'door_vault', 'door_lock', 'pickup', 'clock', 'rods', 'tape_on', 'tape_off' ];
const LOOP = { air_loop: 12, deep_loop: 12, pump_loop: 8, hum_loop: 8, tape_hiss_loop: 8 }; // seconds from one join to the next
const ECHO = [ 'hall', 'vault', 'small', 'ward', 'hot', 'control' ];
const FILES = [ ...Object.entries( TAKES ).flatMap( ( [ n, k ] ) => Array.from( { length: k }, ( _, i ) => `${ n }_${ i + 1 }` ) ), ...SINGLE, ...Object.keys( LOOP ), ...ECHO.map( e => 'ir_' + e ) ];

// the mix, in decibels. The building is quiet, so the few loud things are loud
const MIX = { step_tile: 2, step_conc: 1, step_lino: 2, door: 0, door_vault: - 1, door_lock: 0, good: - 5, bad: - 5, pickup: 0, torch_on: - 5, torch_off: - 5, clock: - 3, rods: 3, chair_back: 9, chair_fwd: 9, drip: - 4, bang: 5, settle: 5, tape_on: - 9, tape_off: - 9 };
const dB = x => 10 ** ( x / 20 );

// each room: its echo, its floor, and how much of the ventilation, the low rumble and the coolant pump reaches it
const room = ( echo, floor, air, deep, pump ) => ( { echo, floor, air, deep, pump } );
const ROOMS = {
	vestibule: room( 'small', 'tile', 0.5, 0.8, 0 ), hall: room( 'hall', 'tile', 0.8, 0.9, 0 ),
	vault: room( 'vault', 'conc', 0.35, 1, 0 ), vaultA: room( 'small', 'conc', 0.12, 1, 0 ), vaultB: room( 'small', 'conc', 0.12, 1, 0 ), vaultC: room( 'small', 'conc', 0.12, 1, 0 ),
	c2: room( 'small', 'tile', 0.6, 0.8, 0 ), monitor: room( 'ward', 'tile', 0.8, 0.6, 0 ), c3: room( 'small', 'tile', 0.6, 0.8, 0.05 ), ante: room( 'small', 'tile', 0.5, 0.9, 0.1 ),
	hot: room( 'hot', 'tile', 0.3, 1.2, 0.2 ), alcove: room( 'small', 'tile', 0.2, 1.2, 0.2 ), infirmary: room( 'ward', 'lino', 0.6, 0.7, 0.2 ), c5: room( 'small', 'tile', 0.5, 0.9, 0.5 ),
	control: room( 'control', 'tile', 0.6, 0.9, 1 ), core: room( 'control', 'tile', 0.3, 1, 1.2 )
};

// water: a tap over the infirmary's sink, and three slow leaks. [ x, y, z, seconds between drips, how uneven ]
const LEAKS = [ [ - 2.7, 0.9, - 85.7, 2.7, 0.1 ], [ 4.3, 0.1, - 37.2, 5, 0.8 ], [ - 1.1, 0.1, - 73.4, 6, 0.8 ], [ 1.3, 0.1, - 19.2, 7, 0.8 ] ];

export class AudioRig {

	constructor() {

		this.ctx = null;
		this.buf = {};
		this.last = {};
		this.rate = 0.2; // clicks per second
		this.onClick = null; // visual LED hook
		this.nextClick = 0;
		this.room = 'vestibule';
		this.calm = false; // lights-on mode: no far-off noises
		this.lamps = []; // positions of the lamps that hum
		this.me = [ 0, 1.65, - 1 ];
		this.side = 1;

	}

	// fetch and decode every file. Safe to call before the player has clicked anything
	load( base ) {

		const O = window.OfflineAudioContext || window.webkitOfflineAudioContext;
		if ( ! O || this.loading ) return this.loading;
		const c = new O( 2, 1, 48000 );
		const one = async ( f, tries = 2 ) => {

			try {

				const r = await fetch( base + f + ( f.startsWith( 'click' ) ? '.wav' : '.mp3' ) );
				if ( ! r.ok ) throw new Error( r.status );
				const data = await r.arrayBuffer();
				this.buf[ f ] = await new Promise( ( ok, no ) => { c.decodeAudioData( data, ok, no ); } );

			} catch ( e ) {

				if ( tries ) { await new Promise( ok => setTimeout( ok, 600 ) ); return one( f, tries - 1 ); }
				console.warn( 'sound', f, e );

			}

		};
		return this.loading = Promise.all( FILES.map( f => one( f ) ) ).then( () => this._furnish() );

	}

	start( ctx ) {

		if ( this.ctx ) { this.ctx.resume(); return; }
		const AC = window.AudioContext || window.webkitAudioContext;
		if ( ! AC && ! ctx ) return;
		ctx = this.ctx = ctx || new AC();

		const comp = ctx.createDynamicsCompressor();
		comp.threshold.value = - 14; comp.ratio.value = 3;
		this.master = this._gain( 0.9 );
		// last, a limiter: a counter gone wild or two loud things at once must not distort. The gain after it undoes the boost the browser adds
		const lim = ctx.createDynamicsCompressor();
		lim.threshold.value = - 3; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.001; lim.release.value = 0.08;
		this.master.connect( comp ).connect( lim ).connect( this._gain( 0.82, ctx.destination ) );
		this.listener = ctx.listener;

		// what never stops goes through one bus, so it can step back while a tape is playing
		this.bed = this._gain( 1, this.master );
		this.beds = { air_loop: this._gain( 0, this.bed ), deep_loop: this._gain( 0, this.bed ), pump_loop: this._gain( 0, this.bed ), hum_loop: this._gain( dB( - 9 ) ) };
		for ( const l of this.lamps ) this.beds.hum_loop.connect( this._panner( [ l.x, l.y, l.z ], 1, 1.8, 'equalpower' ) ).connect( this.bed );

		// one echo per kind of room. What the player carries goes into the echo of the room they are in
		this.echo = {}; this.near = {}; this.carried = this._gain( 1 );
		for ( const e of ECHO ) { this.echo[ e ] = ctx.createConvolver(); this.echo[ e ].connect( this.master ); this.near[ e ] = this._gain( 0, this.echo[ e ] ); this.carried.connect( this.near[ e ] ); }

		this.geigerPan = this._panner( this.me, 0.5, 1 );
		this.geigerGain = this._gain( 0.8, this.master );
		this.geigerPan.connect( this.geigerGain ).connect( this._gain( 0.14, this.carried ) );

		this.nextClick = ctx.currentTime + 0.2;
		this.nextFar = ctx.currentTime + 26;
		this.leaks = LEAKS.map( ( [ , , , s ] ) => ctx.currentTime + s * Math.random() );
		this.timer = setInterval( () => this._schedule(), 25 );
		this._furnish();
		this.enter( this.room, 0.01 );

	}

	// ---------- helpers ----------

	_gain( v, to ) { const g = this.ctx.createGain(); g.gain.value = v; if ( to ) g.connect( to ); return g; }

	_panner( [ x, y, z ], ref, rolloff, model = 'HRTF' ) {

		const p = this.ctx.createPanner();
		Object.assign( p, { panningModel: model, distanceModel: 'inverse', refDistance: ref, rolloffFactor: rolloff } );
		if ( p.positionX ) { p.positionX.value = x; p.positionY.value = y; p.positionZ.value = z; } else p.setPosition( x, y, z );
		return p;

	}

	// start the loops and hand each room its echo, as soon as both the files and the player are ready
	_furnish() {

		const ctx = this.ctx; if ( ! ctx ) return;
		for ( const [ n, to ] of Object.entries( this.beds ) ) if ( this.buf[ n ] && ! to.running ) { to.running = true; this._loop( n, to ); }
		for ( const [ e, v ] of Object.entries( this.echo ) ) {

			const b = this.buf[ 'ir_' + e ]; if ( ! b || v.buffer ) continue;
			if ( b.sampleRate === ctx.sampleRate ) { v.buffer = b; continue; }
			// an echo has to be at the device's own sample rate
			const O = window.OfflineAudioContext || window.webkitOfflineAudioContext, o = new O( 2, Math.ceil( b.duration * ctx.sampleRate ), ctx.sampleRate ), s = o.createBufferSource();
			s.buffer = b; s.connect( o.destination ); s.start();
			o.oncomplete = r => { if ( ! v.buffer ) v.buffer = r.renderedBuffer; }; o.startRendering();

		}

	}

	_loop( n, to, at = 0 ) {

		const s = this.ctx.createBufferSource();
		s.buffer = this.buf[ n ]; s.loop = true; s.loopStart = 0.12; s.loopEnd = 0.12 + LOOP[ n ];
		s.connect( to ); s.start( at, 0.12 + Math.random() * 3 );
		return s;

	}

	_pick( n ) {

		const k = TAKES[ n ]; if ( ! k ) return this.buf[ n ];
		let i; do i = 1 + Math.random() * k | 0; while ( i === this.last[ n ] );
		this.last[ n ] = i;
		return this.buf[ `${ n }_${ i }` ];

	}

	// p: where it is. g: louder or softer, in decibels. wet: how much echo. fall: how fast it fades with distance.
	// dull: a low-pass, in hertz. far: the echo to use when it is not the echo of the player's own room
	_play( n, { p, g = 0, wet = 0.35, fall = 1, dull = 0, rate = 1, delay = 0, pan = 0, take, far } = {} ) {

		const ctx = this.ctx, b = take ? this.buf[ `${ n }_${ take }` ] : this._pick( n ); if ( ! ctx || ! b ) return;
		const t = ctx.currentTime + delay, s = ctx.createBufferSource(), v = this._gain( dB( g + ( MIX[ n ] || 0 ) ) );
		s.buffer = b; s.playbackRate.value = rate; s.connect( v );
		let end = v, d = 0;
		if ( p ) { d = Math.hypot( p[ 0 ] - this.me[ 0 ], p[ 1 ] - this.me[ 1 ], p[ 2 ] - this.me[ 2 ] ); dull = Math.min( dull || 20000, 20000 * Math.exp( - d / 14 ) ); } // air and corners take the top off
		if ( dull && dull < 15000 ) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = dull; f.Q.value = 0.4; v.connect( f ); end = f; }
		if ( p ) end.connect( this._panner( p, 1.6, fall ) ).connect( this.master );
		else if ( pan && ctx.createStereoPanner ) { const q = ctx.createStereoPanner(); q.pan.value = pan; end.connect( q ).connect( this.master ); } else end.connect( this.master );
		if ( wet ) end.connect( this._gain( wet / ( Math.max( 1.6, d ) / 1.6 ) ** ( 0.5 * fall ), this.echo[ far || this._here().echo ] ) ); // the echo fades more slowly than the sound, so far things are mostly echo
		s.start( t );

	}

	_here() { return ROOMS[ this.room ] || ROOMS.hall; }

	// the player walked into a room: its air, its floor, its echo
	enter( name, time = 0.9 ) {

		this.room = ROOMS[ name ] ? name : this.room;
		if ( ! this.ctx ) return;
		const r = this._here(), t = this.ctx.currentTime;
		this.beds.air_loop.gain.setTargetAtTime( r.air * dB( - 5 ), t, time );
		this.beds.deep_loop.gain.setTargetAtTime( r.deep * dB( 1 ), t, time );
		this.beds.pump_loop.gain.setTargetAtTime( r.pump * dB( - 4 ), t, time );
		for ( const e of ECHO ) this.near[ e ].gain.setTargetAtTime( e === r.echo ? 1 : 0, t, 0.25 );

	}

	// ---------- the counter ----------

	_schedule() {

		const ctx = this.ctx; if ( ! ctx ) return;
		const ahead = ctx.currentTime + 0.12;
		// if the rate jumped up, do not wait out an old long interval
		const maxGap = 3 / Math.max( this.rate, 0.05 );
		if ( this.nextClick - ctx.currentTime > maxGap ) this.nextClick = ctx.currentTime + Math.random() * maxGap;
		while ( this.nextClick < ahead ) {

			if ( this.nextClick >= ctx.currentTime - 0.02 ) {

				// hundreds of clicks a second add up, so each one is a little softer when they crowd together
				const s = ctx.createBufferSource(); s.buffer = this._pick( 'click' ) || this._plainClick();
				s.connect( this._gain( 1 / Math.sqrt( 1 + this.rate / 90 ), this.geigerPan ) ); s.start( this.nextClick );
				if ( this.onClick ) { const delay = Math.max( 0, ( this.nextClick - ctx.currentTime ) * 1000 ); setTimeout( this.onClick, delay ); }

			}

			this.nextClick += - Math.log( 1 - Math.random() ) / Math.max( this.rate, 0.05 );

		}

		this._building();

	}

	// only if the recordings have not loaded: a short impulse
	_plainClick() {

		if ( this.plain ) return this.plain;
		const sr = this.ctx.sampleRate, n = Math.floor( sr * 0.012 ), b = this.plain = this.ctx.createBuffer( 1, n, sr ), d = b.getChannelData( 0 );
		for ( let i = 0; i < n; i ++ ) d[ i ] = 0.7 * Math.sin( 2 * Math.PI * 2200 * i / sr ) * Math.exp( - i / sr * 600 );
		return b;

	}

	// ---------- the building: water, and now and then something far away ----------

	_building() {

		const t = this.ctx.currentTime;
		for ( let i = 0; i < LEAKS.length; i ++ ) {

			if ( t < this.leaks[ i ] ) continue;
			const [ x, y, z, s, uneven ] = LEAKS[ i ];
			this.leaks[ i ] = t + s * ( 1 + ( Math.random() * 2 - 1 ) * uneven );
			if ( Math.hypot( x - this.me[ 0 ], z - this.me[ 2 ] ) < 13 ) this._play( 'drip', { p: [ x, y, z ], g: Math.random() * 3 - 2, rate: 0.95 + Math.random() * 0.1, wet: 0.5, fall: 0.9 } );

		}

		if ( t < this.nextFar ) return;
		if ( this.taping ) { this.nextFar = t + 6 + Math.random() * 10; return; } // never over Dr. Kessler
		this.nextFar = t + 26 + Math.random() * 34;
		if ( this.calm ) return;
		// 12 to 20 m up or down the building, never close, never sudden
		const away = ( Math.random() < 0.5 ? - 1 : 1 ) * ( 12 + Math.random() * 8 );
		this._play( Math.random() < 0.65 ? 'settle' : 'bang', { p: [ Math.random() * 4 - 2, 2.4, this.me[ 2 ] + away ], rate: 0.88 + Math.random() * 0.2, wet: 1, fall: 0.7, dull: 1500, far: 'hall' } );

	}

	// ---------- what the player does ----------

	footstep( intensity = 1 ) {

		this.side = - this.side;
		this._play( 'step_' + this._here().floor, { g: 6 * ( intensity - 1 ), rate: 0.95 + Math.random() * 0.1, pan: this.side * 0.1, wet: 0.3 } );

	}

	flashlight( on ) { this._play( on ? 'torch_on' : 'torch_off', { pan: 0.2, wet: 0.12 } ); }

	pickup() { this._play( 'pickup', { wet: 0.25 } ); }

	// a terminal's answer: a relay pulls in and a small bell, or a short buzz. Quiet (never a stinger)
	answer( right, delay = 0 ) { this._play( right ? 'good' : 'bad', { wet: 0.25, delay } ); }

	// ---------- the building's machines ----------

	door( id, p ) {

		const at = [ p.x, 1.6, p.z ], o = { p: at, wet: 0.5, fall: 0.6 };
		if ( id === 'interlock' ) this._play( 'door_lock', o );
		else if ( id.startsWith( 'vault' ) ) this._play( 'door_vault', { ...o, rate: { vaultA: 1, vaultB: 0.95, vaultC: 1.04 }[ id ] || 0.9 } );
		else this._play( 'door', { ...o, take: { barrier0: 1, barrier1: 2, barrier2: 3, monExit: 2 }[ id ] || 1 } );

	}

	// the corridor clock runs ahead. Returns the seconds until it stops with a clunk
	clock() { this._play( 'clock', { wet: 0.4 } ); return 1.86; }

	rods( p ) { this._play( 'rods', { p: [ p.x, p.y, p.z ], wet: 0.6, fall: 0.3, dull: 9000 } ); }

	// the rocking chair, one creak for each end of its swing
	creak( pos, level = 0.5, back = true ) { this._play( back ? 'chair_back' : 'chair_fwd', { p: [ pos.x, pos.y, pos.z ], g: 20 * Math.log10( level / 0.55 ), rate: 0.97 + Math.random() * 0.06, wet: 0.7, fall: 0.8 } ); }

	// ---------- Dr. Kessler's recorder (src/voice.js): the keys, and the tape running ----------

	tapeKey( on, at ) {

		if ( ! this.ctx ) return;
		this._play( on ? 'tape_on' : 'tape_off', { wet: 0, delay: Math.max( 0, at - this.ctx.currentTime ) } );

	}

	tapeHiss( from, to ) {

		if ( ! this.buf.tape_hiss_loop ) return null;
		const g = this._gain( 0, this.master ), s = this._loop( 'tape_hiss_loop', g, from );
		g.gain.setValueAtTime( 0, from ); g.gain.linearRampToValueAtTime( dB( - 16 ), from + 0.1 ); g.gain.setValueAtTime( dB( - 16 ), to - 0.15 ); g.gain.linearRampToValueAtTime( 0, to );
		s.stop( to + 0.05 );
		return [ s, g ];

	}

	// the building steps back a little while a tape is playing
	tape( playing ) { this.taping = playing; if ( this.ctx ) this.bed.gain.setTargetAtTime( playing ? 0.6 : 1, this.ctx.currentTime, 0.5 ); }

	// ---------- once a frame ----------

	setMasterLevel( v, time = 0.5 ) { if ( this.ctx ) this.master.gain.setTargetAtTime( v, this.ctx.currentTime, time ); }

	updateListener( camera, handPos ) {

		const p = camera.position; this.me[ 0 ] = p.x; this.me[ 1 ] = p.y; this.me[ 2 ] = p.z;
		const ctx = this.ctx; if ( ! ctx ) return;
		const l = this.listener, e = camera.matrixWorld.elements, t = ctx.currentTime;
		if ( l.positionX ) {

			l.positionX.setValueAtTime( p.x, t ); l.positionY.setValueAtTime( p.y, t ); l.positionZ.setValueAtTime( p.z, t );
			l.forwardX.setValueAtTime( - e[ 8 ], t ); l.forwardY.setValueAtTime( - e[ 9 ], t ); l.forwardZ.setValueAtTime( - e[ 10 ], t );
			l.upX.setValueAtTime( e[ 4 ], t ); l.upY.setValueAtTime( e[ 5 ], t ); l.upZ.setValueAtTime( e[ 6 ], t );

		} else {

			l.setPosition( p.x, p.y, p.z ); l.setOrientation( - e[ 8 ], - e[ 9 ], - e[ 10 ], e[ 4 ], e[ 5 ], e[ 6 ] );

		}

		if ( this.geigerPan && handPos ) {

			const q = this.geigerPan;
			if ( q.positionX ) { q.positionX.setValueAtTime( handPos.x, t ); q.positionY.setValueAtTime( handPos.y, t ); q.positionZ.setValueAtTime( handPos.z, t ); } else q.setPosition( handPos.x, handPos.y, handPos.z );

		}

	}

}
