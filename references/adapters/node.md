# Node Adapter

Use for JavaScript and TypeScript backends.

## Detect

- `package.json`
- Express/Koa: `express()`, `Router()`, `.get(`, `.post(`, `.use(`
- NestJS: `@Controller`, `@Get`, `@Post`, `@Injectable`, modules
- Prisma: `schema.prisma`, `prisma migrate`
- TypeORM/Sequelize: `@Entity`, `Model.init`, `sequelize.define`

## Read Order

1. `package.json`
2. server/app bootstrap
3. route/controller modules
4. middleware/guards
5. DTOs/validators/schemas
6. services
7. ORM schema/models and migrations
8. tests

## Notes

- In Express, `.use(prefix, router)` can define route prefixes outside route files.
- NestJS decorators provide strong route and DI evidence.
- Zod/Joi/class-validator schemas are strong request validation evidence.

