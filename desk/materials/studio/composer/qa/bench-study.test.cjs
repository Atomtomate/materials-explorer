'use strict';
const test = require('node:test');
const {verify} = require('./bench-study.cjs');

test('offline cuff study agrees with the source design, Station bench and measured renders', verify);
