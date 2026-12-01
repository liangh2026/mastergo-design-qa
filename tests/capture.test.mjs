import test from 'node:test';import assert from 'node:assert/strict';import {validate} from '../scripts/capture.mjs';
test('valid pc',()=>assert.doesNotThrow(()=>validate({platform:'pc',viewport:{width:1440,height:900},nodes:[]})));test('reject combined platform',()=>assert.throws(()=>validate({platform:'multi',viewport:{width:1440,height:900},nodes:[]})));test('invalid viewport',()=>assert.throws(()=>validate({platform:'pc',viewport:{width:0,height:900},nodes:[]})));

test('valid mobile',()=>assert.doesNotThrow(()=>validate({platform:'mobile',viewport:{width:390,height:844},nodes:[]})));test('reject platform array',()=>assert.throws(()=>validate({platform:['pc','mobile'],viewport:{width:390,height:844},nodes:[]})));
