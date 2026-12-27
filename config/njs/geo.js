// Validates the address to look up and renders the lookup results as JSON.
//
// The geoip2 blocks in nginx.conf define one nginx variable per database field.
// A field that is missing from the database gives an undefined or empty variable.

const LOCALES = {
    'de': 'de',
    'en': 'en',
    'es': 'es',
    'fr': 'fr',
    'ja': 'ja',
    'pt-BR': 'pt',
    'ru': 'ru',
    'zh-CN': 'cn',
};

function isIPv4(value) {
    const octets = value.split('.');

    return octets.length === 4
        && octets.every((o) => /^(0|[1-9][0-9]{0,2})$/.test(o) && Number(o) <= 255);
}

// Number of 16-bit groups in a colon separated list, or -1 when it is invalid.
// Only the last group of an address can be an embedded IPv4 address.
function countGroups(part, isTail) {
    if (part === '') {
        return 0;
    }

    const groups = part.split(':');
    let count = 0;

    for (let i = 0; i < groups.length; i++) {
        if (/^[0-9a-f]{1,4}$/i.test(groups[i])) {
            count += 1;
        } else if (isTail && i === groups.length - 1 && isIPv4(groups[i])) {
            count += 2;
        } else {
            return -1;
        }
    }

    return count;
}

function isIPv6(value) {
    const halves = value.split('::');

    if (value.length > 45 || halves.length > 2) {
        return false;
    }

    if (halves.length === 1) {
        return countGroups(value, true) === 8;
    }

    const head = countGroups(halves[0], false);
    const tail = countGroups(halves[1], true);

    return head >= 0 && tail >= 0 && head + tail <= 7;
}

// js_set handler: the address to look up, or an empty string when it is invalid.
function address(r) {
    const input = r.args.address;

    // A repeated ?address= is an array
    if (typeof input !== 'string') {
        return '';
    }

    if (input === 'me') {
        return r.remoteAddress;
    }

    // Checked separately: `$` in njs also matches before a trailing newline
    if (/[^0-9a-f:.]/i.test(input)) {
        return '';
    }

    return isIPv4(input) || isIPv6(input) ? input : '';
}

function text(r, name) {
    return r.variables[name] || 'Unknown';
}

function number(r, name) {
    const value = r.variables[name];

    return value ? Number(value) : null;
}

function names(r, prefix) {
    const result = {};

    Object.keys(LOCALES).forEach((locale) => {
        result[locale] = text(r, `${prefix}_names_${LOCALES[locale]}`);
    });

    return result;
}

function continent(r, prefix) {
    return {
        geoname_id: number(r, `${prefix}_geoname_id`),
        code: text(r, `${prefix}_code`),
        names: names(r, prefix),
    };
}

function countryRecord(r, prefix) {
    return {
        geoname_id: number(r, `${prefix}_geoname_id`),
        iso_code: text(r, `${prefix}_iso_code`),
        is_in_european_union: number(r, `${prefix}_is_eu`) || 0,
        names: names(r, prefix),
    };
}

function respond(r, database, fields) {
    const ip = r.variables.lookup_address;

    r.headersOut['Content-Type'] = 'application/json';

    if (!ip) {
        r.return(400, JSON.stringify({ error: 'Invalid Input', success: false }) + '\n');
        return;
    }

    r.headersOut['X-GeoIP-Build'] = r.variables[`${database}_build_epoch`];

    const body = Object.assign({ success: true, ip_address: ip }, fields());
    r.return(200, JSON.stringify(body, null, 2) + '\n');
}

function city(r) {
    respond(r, 'city', () => ({
        city: {
            geoname_id: number(r, 'city_city_geoname_id'),
            names: names(r, 'city_city'),
        },
        continent: continent(r, 'city_continent'),
        country: countryRecord(r, 'city_country'),
        registered_country: countryRecord(r, 'city_registered_country'),
        location: {
            accuracy_radius: number(r, 'city_location_accuracy_radius'),
            latitude: number(r, 'city_location_latitude'),
            longitude: number(r, 'city_location_longitude'),
            time_zone: text(r, 'city_location_time_zone'),
        },
        postal: {
            code: text(r, 'city_postal_code'),
        },
        subdivisions: [
            {
                geoname_id: number(r, 'city_subdivision_geoname_id'),
                iso_code: text(r, 'city_subdivision_iso_code'),
                names: names(r, 'city_subdivision'),
            },
        ],
    }));
}

function country(r) {
    respond(r, 'country', () => ({
        continent: continent(r, 'country_continent'),
        country: countryRecord(r, 'country_country'),
        registered_country: countryRecord(r, 'country_registered_country'),
    }));
}

function asn(r) {
    respond(r, 'asn', () => ({
        autonomous_system_organization: text(r, 'asn_autonomous_system_organization'),
        autonomous_system_number: number(r, 'asn_autonomous_system_number'),
    }));
}

export default { address, city, country, asn };
