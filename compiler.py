from enum import Enum, auto
import re
import random
import string

def gen_random_string(n:int) -> str:
    return "".join(random.choice(string.ascii_letters - string.digits) for _ in range(n))

class TokenType(Enum):
    NUMBER = auto()
    IDENT = auto()

    IF = auto()
    ELIF = auto()
    ELSE = auto()
    WHILE = auto()
    # FOR = auto()
    FUNCTION = auto()
    RETURN = auto()
    # BREAK = auto()
    # CONTINUE = auto()
    # VAR = auto()
    # CONST = auto()

    PLUS = auto()
    MINUS = auto()
    AND = auto()
    OR = auto()
    NOT = auto()

    EQ = auto() # ==
    NE = auto()
    LE = auto()
    GE = auto()
    LT = auto()
    GT = auto()

    ASSIGN = auto() # =
    PLUS_ASSIGN = auto()
    MINUS_ASSIGN = auto()
    AND_ASSIGN = auto()
    OR_ASSIGN = auto()
    
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    COMMA = auto()
    SEMI = auto()

    EOF = auto()

keywords = {
    "if" : TokenType.IF,
    "elif" : TokenType.ELIF,
    "else" : TokenType.ELSE,
    "while" : TokenType.WHILE,
    "function" : TokenType.FUNCTION,
    "return" : TokenType.RETURN,
    # "var" : TokenType.VAR,
}
specials = {
    "+" : TokenType.PLUS,
    "-" : TokenType.MINUS,
    "&" : TokenType.AND,
    "|" : TokenType.OR,
    "!" : TokenType.NOT,
    "==" : TokenType.EQ,
    "!=" : TokenType.NE,
    "<=" : TokenType.LE,
    ">=" : TokenType.GE,
    "<" : TokenType.LT,
    ">" : TokenType.GT,
    "=" : TokenType.ASSIGN,
    "+=" : TokenType.PLUS_ASSIGN,
    "-=" : TokenType.MINUS_ASSIGN,
    "&=" : TokenType.AND_ASSIGN,
    "|=" : TokenType.OR_ASSIGN,
    "(" : TokenType.LPAREN,
    ")" : TokenType.RPAREN,
    "{" : TokenType.LBRACE,
    "}" : TokenType.RBRACE,
    "," : TokenType.COMMA,
    ";" : TokenType.SEMI,
}



class Token:
    def __init__(self, type: TokenType, value, line: int, col: int):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

    def __str__(self):
        text = self.type.name
        if self.type in {TokenType.NUMBER, TokenType.IDENT}:
            text += f"({self.value})"
        return text
    
    def is_type(self, type:TokenType):
        return self.type is type

class CompileError(Exception):
    def __init__(self, message, token:Token=None, line:int=None, col:int=None):
        self.message = message
        self.token = token
        self.line = line if token is None else token.line
        self.col = col if token is None else token.col
    def __str__(self):
        if self.token is None:
            text = ""
        else:
            text = self.token.__dict__
        return f"{self.message}\n--> line {self.line}, column {self.col}\n{text}"

class SyntaxError(CompileError): pass

class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.col = 1

    def step(self):
        if self.peek() == "\n":
            self.line += 1
            self.col = 0
        self.col += 1
        self.pos += 1

    def peek(self, delay:int=0, length:int=1) -> str:
        return self.source[self.pos+delay:self.pos+delay+length]

    def skip_blank_and_comments(self):
        skip_letters = {" ", "\n", "\t"}

        while not self.eof():
            letter = self.peek()
            
            if letter in skip_letters:
                self.step()
                continue

            if letter == "#":
                while not self.eof() and self.peek() != "\n":
                    self.step()
                continue

            break

    def eof(self) -> bool:
        return self.pos >= len(self.source)
    
    def is_special_character(self) -> bool:
        return any(self.peek() in k for k in specials.keys())
    
    def read_number(self) -> Token:
        length = 1
        while re.fullmatch(r"[0-9]+", self.peek(length=length)):
            length += 1
        length -= 1
        number = int(self.peek(length=length))
        for _ in range(length):
            self.step()
        return Token(TokenType.NUMBER, number, self.line, self.col)

    def read_ident_or_keyword(self) -> Token:
        length = 1
        while re.fullmatch(r"[A-Za-z_$:.][A-Za-z0-9_$:.]*", self.peek(length=length)):
            length += 1
        length -= 1
        letters = self.peek(length=length)
        for _ in range(length):
            self.step()

        if letters in keywords:
            return Token(keywords[letters], letters, self.line, self.col)
        else:
            return Token(TokenType.IDENT, letters, self.line, self.col)

    def read_special_character(self) -> Token:
        length = 1

        def candidates() -> list:
            return [k for k in specials.keys() if self.peek(length=length) in k]

        while len(candidates()) >= 1:
            length += 1
        length -= 1
        character = self.peek(length=length)
        if not character in specials:
            raise SyntaxError(f"使用できない記号が含まれています：{self.peek(length=length)}", line=self.line, col=self.col)
        
        for _ in range(len(character)):
            self.step()
        return Token(specials[character], character, self.line, self.col)
            

    def next(self) -> Token:

        self.skip_blank_and_comments()

        if self.eof():
            return Token(TokenType.EOF, None, self.line, self.col)

        if re.fullmatch(r"[0-9]", self.peek()):
            return self.read_number()

        if re.fullmatch(r"[A-Za-z_$:.]", self.peek()):
            return self.read_ident_or_keyword()

        if self.is_special_character():
            return self.read_special_character()

        raise SyntaxError(f"使用できない文字が含まれています：{self.peek()}", line=self.line, col=self.col)


class Program:
    def __init__(self, nodes:list):
        self.nodes = nodes

class Block:
    def __init__(self, nodes:list):
        self.nodes = nodes

class ASTNode: pass
class Statement(ASTNode): pass

class Expression(ASTNode): pass
class BinaryOp(Expression):
    def __init__(self, left:Expression, right:Expression, operator:TokenType):
        self.left = left
        self.right = right
        self.operator = operator
class UnaryOp(Expression):
    def __init__(self, target:Expression, operator:TokenType):
        self.target = target
        self.operator = operator
class Literal(Expression):
    def __init__(self, value):
        self.value = value
class Variable(Expression):
    def __init__(self, name:str):
        self.name = name
class Call(Expression):
    def __init__(self, function:str, args:list):
        self.function = function
        self.args = args

class Function(Statement):
    def __init__(self, name:str, args:list, block:Block):
        self.name = name
        self.args = args
        self.block = block

class While(Statement):
    def __init__(self, condition:Expression, block:Block):
        self.condition = condition
        self.block = block

class If(Statement):
    def __init__(self, conditions:list, blocks:list):
        self.conditions = conditions
        self.blocks = blocks

class Assign(Statement):
    def __init__(self, target:str, expression:Expression):
        self.target = target
        self.expression = expression

class Compound(Assign):
    def __init__(self, target:str, operator:TokenType, expression:Expression):
        super().__init__(target, expression)
        self.operator = operator

class Return(Statement):
    def __init__(self, expression:Expression):
        self.expression = expression

class Parser:
    def __init__(self, lexer:Lexer):
        self.tokens = []
        while True:
            a = lexer.next()
            self.tokens.append(a)
            if a.type is TokenType.EOF:
                break
        self.pos = 0

    def peek(self, delay:int=0) -> Token:
        return self.tokens[self.pos+delay]
    
    def step(self, expect:TokenType=None) -> Token:
        if not expect is None and not self.is_type(expect):
            raise SyntaxError(f"{expect.name}が必要です", token=self.peek())
        self.pos += 1
        return self.peek(-1)
    
    def is_type(self, type, delay:int=0):
        if isinstance(type, TokenType):
            return self.peek(delay).is_type(type)
        elif hasattr(type, "__iter__"): # イテレーター
            return any(self.peek(delay).is_type(t) for t in type)
        else:
            raise TypeError("Parser.is_type() can get TokenType or iterator[TokenType] as type")

    def eof(self) -> bool:
        return self.is_type(TokenType.EOF)
    
    def parse_function(self) -> Function:
        self.step(TokenType.FUNCTION)
        name = self.step(TokenType.IDENT).value
        self.step(TokenType.LPAREN)
        args = []
        while not self.is_type(TokenType.RPAREN):
            args.append(self.step(TokenType.IDENT))
            if self.is_type(TokenType.RPAREN):
                break
            self.step(TokenType.COMMA)
        self.step(TokenType.RPAREN)
        block = self.parse_block()
        return Function(name, args, block)
    
    def parse_statement(self):
        if self.is_type(TokenType.IF):
            return self.parse_if()
        elif self.is_type(TokenType.WHILE):
            return self.parse_while()
        elif self.is_type(TokenType.RETURN):
            return self.parse_return()
        elif self.is_type(TokenType.IDENT):
            return self.parse_assign()
        elif self.is_type(TokenType.FUNCTION):
            return self.parse_function()
        else:
            raise SyntaxError(f"IF、WHILE、RETURN、IDENT, FUNCTIONのいずれかが必要です", token=self.peek())
        
    def parse_return(self) -> Return:
        self.step(TokenType.RETURN)
        expression = self.parse_expression()
        self.step(TokenType.SEMI)
        return Return(expression)
        
    def parse_if(self) -> If:
        self.step(TokenType.IF)
        self.step(TokenType.LPAREN)
        conditions = [self.parse_expression()]
        self.step(TokenType.RPAREN)
        blocks = [self.parse_block()]
        while self.is_type(TokenType.ELIF):
            self.step(TokenType.ELIF)
            self.step(TokenType.LPAREN)
            conditions.append(self.parse_expression())
            self.step(TokenType.RPAREN)
            blocks.append(self.parse_block())
        if self.is_type(TokenType.ELSE):
            self.step(TokenType.ELSE)
            self.step(TokenType.LPAREN)
            conditions.append(self.parse_expression())
            self.step(TokenType.RPAREN)
            blocks.append(self.parse_block())
        return If(conditions, blocks)

    def parse_assign(self) -> Assign:
        target = self.step(TokenType.IDENT).value
        if self.is_type(TokenType.ASSIGN):
            self.step(TokenType.ASSIGN)
            expression = self.parse_expression()
            self.step(TokenType.SEMI)
            return Assign(target, expression)
        elif self.is_type({TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN, TokenType.AND_ASSIGN, TokenType.OR_ASSIGN}):
            operator = self.step()
            expression = self.parse_expression()
            self.step(TokenType.SEMI)
            return Compound(target, operator, expression)
        
        
    def parse_while(self) -> While:
        self.step(TokenType.WHILE)
        self.step(TokenType.LPAREN)
        condition = self.parse_expression()
        self.step(TokenType.RPAREN)
        block = self.parse_block()
        return While(condition, block)
    
    def parse_block(self) -> Block:
        self.step(TokenType.LBRACE)
        nodes = []
        while not self.is_type(TokenType.RBRACE):
            nodes.append(self.parse_statement())
        self.step(TokenType.RBRACE)
        return Block(nodes)
    
    def parse_program(self) -> Program:
        nodes = []
        while not self.eof():
            nodes.append(self.parse_statement())
        return Program(nodes)

    def parse_expression(self) -> Expression:
        return self.parse_or()
    
    def parse_or(self):
        node = self.parse_and()
        while self.is_type(TokenType.OR):
            self.step(TokenType.OR)
            right = self.parse_and()
            node = BinaryOp(node, right, TokenType.OR)
        return node
    
    def parse_and(self):
        node = self.parse_equality()
        while self.is_type(TokenType.AND):
            self.step(TokenType.AND)
            right = self.parse_equality()
            node = BinaryOp(node, right, TokenType.AND)
        return node
    
    def parse_equality(self):
        node = self.parse_relational()
        while self.is_type({TokenType.EQ, TokenType.NE}):
            operator = self.step()
            right = self.parse_relational()
            node = BinaryOp(node, right, operator)
        return node
    
    def parse_relational(self):
        node = self.parse_additional()
        while self.is_type({TokenType.GE, TokenType.GT, TokenType.LE, TokenType.LT}):
            operator = self.step()
            right = self.parse_additional()
            node = BinaryOp(node, right, operator)
        return node
    
    def parse_additional(self):
        node = self.parse_unary()
        while self.is_type({TokenType.PLUS, TokenType.MINUS}):
            operator = self.step()
            right = self.parse_unary()
            node = BinaryOp(node, right, operator)
        return node
        
    def parse_unary(self):
        if self.is_type({TokenType.NOT, TokenType.MINUS}):
            operator = self.step()
            target = self.parse_unary()
            return UnaryOp(operator, target)
        else:
            return self.parse_primary()

    def parse_primary(self):
        if self.is_type(TokenType.LPAREN):
            self.step(TokenType.LPAREN)
            node = self.parse_expression()
            self.step(TokenType.RPAREN)
            return node
        elif self.is_type(TokenType.NUMBER):
            return Literal(self.step().value)
        elif self.is_type(TokenType.IDENT):
            name = self.step().value
            if self.is_type(TokenType.LPAREN):
                args = []
                while not self.is_type(TokenType.RPAREN):
                    args.append(self.step(TokenType.IDENT))
                    if self.is_type(TokenType.RPAREN):
                        break
                    self.step(TokenType.COMMA)
                self.step(TokenType.RPAREN)
                return Call(name, args)
            return Variable(name)
        
        raise SyntaxError(f"式が間違っています", token=self.peek())


class Symbol:
    def __init__(self, name:str, source_name:str, symbol_type:TokenType):
        self.name = name
        self.source_name = source_name
        self.symbol_type = symbol_type

class Scope:
    def __init__(self, parent):
        self.parent = parent
        self.scope_id = "" if parent is None else gen_random_string(8)
        self.symbols = {}

    def define(self, symbol:Symbol):
        pass

    def lookup(self, name:str):
        pass


class Analyser:
    def __init__(self, parser:Parser):
        self.root = parser.parse_program()
        self.scope = None

    def enter_scope(self):
        self.scope = Scope(self.scope)

    def leave_scope(self):
        self.scope = self.scope.parent

    def visit_program(self):
        scope = Scope(None)
        self.root.scope = scope
        for node in self.root.nodes:
            self.visit_statement(self, node, scope)

    def visit_statement(self, node:Statement, scope:Scope):
        if node.is_type(TokenType.ASSIGN):
            self.visit_assign(self, node, scope)
        elif node.is_type(TokenType.IF):
            self.visit_if(self, node, scope)
        elif node.is_type(TokenType.WHILE):
            self.visit_while(self, node, scope)
        elif node.is_type(TokenType.FUNCTION):
            self.visit_function(self, node, scope)
        elif node.is_type(TokenType.RETURN):
            self.visit_return(self, node, scope)
        else:
            raise CompileError(f"Analyser.visit_statement().nodeに{node}が来ました！")
        
    def visit_return(self, node:Return, scope:Scope):
        if scope.parent_node is None:
            raise SyntaxError("RETURNはFUNCTIONの外側で呼び出せません!")

        
        



    
    



lexer = Lexer("""function name(arg1) {
temp1 = -1024;
              }
              """)

parser = Parser(lexer)

analyser = Analyser(parser)
analyser.visit_program()


