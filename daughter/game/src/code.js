// Completion code. Everything happens in the browser. The username is never sent anywhere; it is kept only in this browser's saved game.

const CODE_ALPHABET = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';

export function normalizeUser( u ) {

	u = ( u || '' ).trim().toLowerCase().replace( / /g, '' );
	const at = u.indexOf( '@' );
	return at >= 0 ? u.slice( 0, at ) : u;

}

// compact SHA-256 (pure JS)
function sha256( bytes ) {

	const K = new Uint32Array( [ 0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2 ] );
	const H = new Uint32Array( [ 0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19 ] );
	const len = bytes.length, total = ( ( len + 9 + 63 ) >> 6 ) << 6;
	const m = new Uint8Array( total ); m.set( bytes ); m[ len ] = 0x80;
	const bits = len * 8; const dv = new DataView( m.buffer );
	dv.setUint32( total - 4, bits >>> 0 ); dv.setUint32( total - 8, Math.floor( bits / 4294967296 ) );
	const W = new Uint32Array( 64 );
	const r = ( x, n ) => ( x >>> n ) | ( x << ( 32 - n ) );
	for ( let o = 0; o < total; o += 64 ) {

		for ( let i = 0; i < 16; i ++ ) W[ i ] = dv.getUint32( o + i * 4 );
		for ( let i = 16; i < 64; i ++ ) {

			const s0 = r( W[ i - 15 ], 7 ) ^ r( W[ i - 15 ], 18 ) ^ ( W[ i - 15 ] >>> 3 );
			const s1 = r( W[ i - 2 ], 17 ) ^ r( W[ i - 2 ], 19 ) ^ ( W[ i - 2 ] >>> 10 );
			W[ i ] = ( W[ i - 16 ] + s0 + W[ i - 7 ] + s1 ) >>> 0;

		}

		let [ a, b, c, d, e, f, g, h ] = H;
		for ( let i = 0; i < 64; i ++ ) {

			const t1 = ( h + ( r( e, 6 ) ^ r( e, 11 ) ^ r( e, 25 ) ) + ( ( e & f ) ^ ( ~ e & g ) ) + K[ i ] + W[ i ] ) >>> 0;
			const t2 = ( ( r( a, 2 ) ^ r( a, 13 ) ^ r( a, 22 ) ) + ( ( a & b ) ^ ( a & c ) ^ ( b & c ) ) ) >>> 0;
			h = g; g = f; f = e; e = ( d + t1 ) >>> 0; d = c; c = b; b = a; a = ( t1 + t2 ) >>> 0;

		}

		H[ 0 ] = ( H[ 0 ] + a ) >>> 0; H[ 1 ] = ( H[ 1 ] + b ) >>> 0; H[ 2 ] = ( H[ 2 ] + c ) >>> 0; H[ 3 ] = ( H[ 3 ] + d ) >>> 0;
		H[ 4 ] = ( H[ 4 ] + e ) >>> 0; H[ 5 ] = ( H[ 5 ] + f ) >>> 0; H[ 6 ] = ( H[ 6 ] + g ) >>> 0; H[ 7 ] = ( H[ 7 ] + h ) >>> 0;

	}

	const out = new Uint8Array( 32 );
	for ( let i = 0; i < 8; i ++ ) new DataView( out.buffer ).setUint32( i * 4, H[ i ] );
	return out;

}

const P = [ 239, 164, 158, 237, 122, 95, 149, 254, 59, 136, 146, 138, 52, 90, 42, 241, 250, 0, 155, 239, 72, 60, 50, 185 ], Q = [ 127, 89, 185, 4, 91, 48, 37, 9, 106, 52, 159, 18, 54, 38, 117, 67, 186, 173, 159, 195, 58, 165, 101, 202 ];
const cat = ( ...parts ) => { const out = new Uint8Array( parts.reduce( ( n, p ) => n + p.length, 0 ) ); let o = 0; for ( const p of parts ) { out.set( p, o ); o += p.length; } return out; };

function stamp( prefix, username, fields ) {

	const enc = new TextEncoder(), k = Uint8Array.from( P, ( v, i ) => v ^ Q[ ( i * 7 + 3 ) % 24 ] );
	const h = sha256( cat( sha256( cat( k, [ 31 ], enc.encode( normalizeUser( username ) ) ) ), [ 31 ], enc.encode( fields.join( '|' ) ), [ 31 ], k.slice().reverse() ) );
	let v = 0n;
	for ( let i = 0; i < 5; i ++ ) v = ( v << 8n ) | BigInt( h[ i ] );
	let s = '';
	for ( let i = 0; i < 8; i ++ ) s += CODE_ALPHABET[ Number( ( v >> BigInt( 35 - 5 * i ) ) & 31n ) ];
	return `${ prefix }-${ s.slice( 0, 4 ) }-${ s.slice( 4 ) }`;

}

export const dayKey = d => `${ d.getFullYear() }-${ String( d.getMonth() + 1 ).padStart( 2, '0' ) }-${ String( d.getDate() ).padStart( 2, '0' ) }`;

// Daughter's code: D2L username, points (0-6, sent as half-points) and the local date
export function certCode( prefix, username, pts, day ) {

	return stamp( prefix, username, [ prefix, Math.round( pts * 2 ), day ] );

}
