# The app only starts with its own login key

## Why
`docker-compose.yml` set `JWT_SECRET` to a text that everybody can read on GitHub, and the profile `postgres` fell back to the development value.

## Plan
1. Take the default away in the profile `postgres`.
2. Take the example out of `docker-compose.yml`, and ask for a real value there.
3. Refuse the old example, because installations may still have it.

## What changed
| File | Change |
| --- | --- |
| `application-postgres.yml` | `app.jwt.secret` comes from `JWT_SECRET`, without a default |
| `docker-compose.yml` | Compose stops with a message while `JWT_SECRET` isn't set |
| `JwtService.java` | The old example is refused at the start |
| `docs/configuration-and-security.md` | Says so |

## How it was tested
All 32 Java tests pass. They use H2, where nothing changes. I started the app by hand with the profile `postgres`: without `JWT_SECRET` it stops with a message, and with one it starts.

## Risk
Medium: an installation without its own key doesn't start after this release.

## What I noticed
Nothing else.
